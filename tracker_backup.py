import uuid
from datetime import datetime
from typing import List, Dict, Any
from storage import Storage
from utils import generate_id, format_currency, format_percentage, validate_stock_code, validate_positive_number, get_current_date, get_current_datetime, calculate_profit_loss, calculate_profit_loss_rate

class StockTracker:
    """股票操作记录核心类"""

    def __init__(self, data_dir: str = "data"):
        self.storage = Storage(data_dir)
        self.trades = self.storage.load_trades()
        self.positions = self.storage.load_positions()

    def add_trade(self, stock_code: str, stock_name: str, action: str, price: float, quantity: int, fee: float = 0.0) -> bool:
        """添加交易记录"""
        # 验证输入
        if not validate_stock_code(stock_code):
            print("Error: Stock code format incorrect (should be 6 digits)")
            return False

        if not validate_positive_number(price, "价格"):
            return False

        if not validate_positive_number(quantity, "数量"):
            return False

        if action.lower() not in ['buy', 'sell']:
            print("Error: Action must be 'buy' or 'sell'")
            return False

        # 创建交易记录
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

        # 添加到交易列表
        self.trades.append(trade)

        # 保存交易记录
        if self.storage.save_trades(self.trades):
            # 重新计算持仓
            self._calculate_positions()
            print(f"Trade record added: {stock_code} {action} {quantity} shares @ {format_currency(price)}")
            return True
        else:
            # 如果保存失败，移除刚才添加的交易
            self.trades.pop()
            return False

    def _calculate_positions(self):
        """计算当前持仓"""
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
                # 卖出时减少成本（按平均成本计算）
                if positions[code]["avg_cost"] > 0:
                    positions[code]["total_cost"] -= positions[code]["avg_cost"] * quantity

            # 计算平均成本
            if positions[code]["quantity"] > 0:
                positions[code]["avg_cost"] = positions[code]["total_cost"] / positions[code]["quantity"]
            else:
                positions[code]["avg_cost"] = 0.0
                positions[code]["total_cost"] = 0.0

        # 移除数量为0的持仓
        positions = {k: v for k, v in positions.items() if v["quantity"] > 0}

        self.positions = positions
        self.storage.save_positions(positions)

    def get_positions(self) -> Dict:
        """获取当前持仓"""
        return self.positions

    def get_position_summary(self) -> List[Dict]:
        """获取持仓摘要（用于显示）"""
        summary = []
        for code, pos in self.positions.items():
            summary.append({
                "股票代码": pos["stock_code"],
                "股票名称": pos["stock_name"],
                "持有数量": pos["quantity"],
                "平均成本": format_currency(pos["avg_cost"]),
                "总成本": format_currency(pos["total_cost"])
            })
        return summary

    def get_daily_summary(self, date: str = None) -> Dict:
        """获取日报统计"""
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
        """获取月报统计"""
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
        """导出交易记录到CSV"""
        if filename is None:
            filename = f"trades_export_{get_current_date()}.csv"

        # 准备导出数据
        export_data = []
        for trade in self.trades:
            export_data.append({
                "交易ID": trade["id"],
                "股票代码": trade["stock_code"],
                "股票名称": trade["stock_name"],
                "操作": "买入" if trade["action"] == "buy" else "卖出",
                "价格": trade["price"],
                "数量": trade["quantity"],
                "金额": trade["price"] * trade["quantity"],
                "手续费": trade["fee"],
                "交易时间": trade["timestamp"],
                "交易日期": trade["date"]
            })

        from utils import export_to_csv
        export_to_csv(export_data, filename)
        return filename

    def get_all_trades(self) -> List[Dict]:
        """获取所有交易记录"""
        return self.trades

    def clear_all_data(self) -> bool:
        """清空所有数据（谨慎使用）"""
        try:
            self.trades = []
            self.positions = {}
            self.storage.save_trades(self.trades)
            self.storage.save_positions(self.positions)
            print("所有数据已清空")
            return True
        except Exception as e:
            print(f"清空数据失败: {e}")
            return False