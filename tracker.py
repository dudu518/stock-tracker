import uuid
from datetime import datetime
from typing import List, Dict, Any
from storage import Storage
from utils import generate_id, format_currency, format_percentage, validate_stock_code, validate_positive_number, get_current_date, get_current_datetime, calculate_profit_loss, calculate_profit_loss_rate

class StockTracker:
    """Stock trading tracker core class"""

    def __init__(self, data_dir: str = "data"):
        self.storage = Storage(data_dir)
        self.trades = self.storage.load_trades()
        self.positions = self.storage.load_positions()

    def add_trade(self, stock_code: str, stock_name: str, action: str, price: float, quantity: int, fee: float = 0.0) -> bool:
        """Add a trade record"""
        # Validate input
        if not validate_stock_code(stock_code):
            print("Error: Stock code format incorrect (should be 6 digits)")
            return False

        if not validate_positive_number(price, "Price"):
            return False

        if not validate_positive_number(quantity, "Quantity"):
            return False

        if action.lower() not in ['buy', 'sell']:
            print("Error: Action must be 'buy' or 'sell'")
            return False

        # Create trade record
        trade = {
            "id": generate_id(),
            "stock_code": stock_code,
            "stock_name": stock_name,
            "action": action.lower(),
            "price": float(price),
            "quantity": int(quantity),
            "fee": float(fee),
            "timestamp": get_current_datetime(),
            "date": get_current_date()
        }

        # Add to trades list
        self.trades.append(trade)

        # Save trades
        if self.storage.save_trades(self.trades):
            # Recalculate positions
            self._calculate_positions()
            print(f"Trade record added: {stock_code} {action} {quantity} shares @ {format_currency(price)}")
            return True
        else:
            # If save failed, remove the trade
            self.trades.pop()
            return False

    def _calculate_positions(self):
        """Calculate current positions"""
        positions = {}

        for trade in self.trades:
            code = trade["stock_code"]
            name = trade["stock_name"]
            action = trade["action"]
            price = trade["price"]
            quantity = trade["quantity"]

            if code not in positions:
                positions[code] = {
                    "stock_code": code,
                    "stock_name": name,
                    "quantity": 0,
                    "total_cost": 0.0,
                    "avg_cost": 0.0
                }

            if action == 'buy':
                positions[code]["quantity"] += quantity
                positions[code]["total_cost"] += price * quantity
            elif action == 'sell':
                positions[code]["quantity"] -= quantity
                # Reduce cost when selling (based on average cost)
                if positions[code]["avg_cost"] > 0:
                    positions[code]["total_cost"] -= positions[code]["avg_cost"] * quantity

            # Calculate average cost
            if positions[code]["quantity"] > 0:
                positions[code]["avg_cost"] = positions[code]["total_cost"] / positions[code]["quantity"]
            else:
                positions[code]["avg_cost"] = 0.0
                positions[code]["total_cost"] = 0.0

        # Remove positions with zero quantity
        positions = {k: v for k, v in positions.items() if v["quantity"] > 0}

        self.positions = positions
        self.storage.save_positions(positions)

    def get_positions(self) -> Dict:
        """Get current positions"""
        return self.positions

    def get_position_summary(self) -> List[Dict]:
        """Get position summary for display"""
        summary = []
        for code, pos in self.positions.items():
            summary.append({
                "Stock Code": pos["stock_code"],
                "Stock Name": pos["stock_name"],
                "Quantity": pos["quantity"],
                "Avg Cost": format_currency(pos["avg_cost"]),
                "Total Cost": format_currency(pos["total_cost"])
            })
        return summary

    def get_daily_summary(self, date: str = None) -> Dict:
        """Get daily summary statistics"""
        if date is None:
            date = get_current_date()

        daily_trades = [t for t in self.trades if t["date"] == date]

        total_buy_amount = 0
        total_sell_amount = 0
        buy_count = 0
        sell_count = 0

        for trade in daily_trades:
            amount = trade["price"] * trade["quantity"]
            if trade["action"] == 'buy':
                total_buy_amount += amount
                buy_count += 1
            else:
                total_sell_amount += amount
                sell_count += 1

        return {
            "date": date,
            "total_trades": len(daily_trades),
            "buy_trades": buy_count,
            "sell_trades": sell_count,
            "total_buy_amount": total_buy_amount,
            "total_sell_amount": total_sell_amount,
            "net_amount": total_sell_amount - total_buy_amount
        }

    def get_monthly_summary(self, year: int = None, month: int = None) -> Dict:
        """Get monthly summary statistics"""
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month

        monthly_trades = [
            t for t in self.trades
            if datetime.strptime(t["date"], "%Y-%m-%d").year == year
            and datetime.strptime(t["date"], "%Y-%m-%d").month == month
        ]

        total_buy_amount = 0
        total_sell_amount = 0
        buy_count = 0
        sell_count = 0

        for trade in monthly_trades:
            amount = trade["price"] * trade["quantity"]
            if trade["action"] == 'buy':
                total_buy_amount += amount
                buy_count += 1
            else:
                total_sell_amount += amount
                sell_count += 1

        return {
            "year": year,
            "month": month,
            "total_trades": len(monthly_trades),
            "buy_trades": buy_count,
            "sell_trades": sell_count,
            "total_buy_amount": total_buy_amount,
            "total_sell_amount": total_sell_amount,
            "net_amount": total_sell_amount - total_buy_amount
        }

    def export_trades_to_csv(self, filename: str = None) -> str:
        """Export trades to CSV"""
        if filename is None:
            filename = f"trades_export_{get_current_date()}.csv"

        # Prepare export data
        export_data = []
        for trade in self.trades:
            export_data.append({
                "Trade ID": trade["id"],
                "Stock Code": trade["stock_code"],
                "Stock Name": trade["stock_name"],
                "Action": "Buy" if trade["action"] == "buy" else "Sell",
                "Price": trade["price"],
                "Quantity": trade["quantity"],
                "Amount": trade["price"] * trade["quantity"],
                "Fee": trade["fee"],
                "Timestamp": trade["timestamp"],
                "Date": trade["date"]
            })

        from utils import export_to_csv
        export_to_csv(export_data, filename)
        return filename

    def get_all_trades(self) -> List[Dict]:
        """Get all trade records"""
        return self.trades

    def clear_all_data(self) -> bool:
        """Clear all data (use with caution)"""
        try:
            self.trades = []
            self.positions = {}
            self.storage.save_trades(self.trades)
            self.storage.save_positions(self.positions)
            print("All data cleared")
            return True
        except Exception as e:
            print(f"Failed to clear data: {e}")
            return False