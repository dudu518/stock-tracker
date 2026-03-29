import argparse
import sys
from datetime import datetime
from tracker import StockTracker
from utils import format_currency, format_percentage

class CLI:
    """Command Line Interface class"""

    def __init__(self):
        self.tracker = StockTracker()
        self.parser = self._setup_parser()

    def _setup_parser(self):
        """Setup command line argument parser"""
        parser = argparse.ArgumentParser(description='Stock Trading Tracker')
        subparsers = parser.add_subparsers(dest='command', help='Available commands')

        # Add trade record command
        add_parser = subparsers.add_parser('add', help='Add trade record')
        add_parser.add_argument('--code', required=True, help='Stock code (6 digits)')
        add_parser.add_argument('--name', required=True, help='Stock name')
        add_parser.add_argument('--action', required=True, choices=['buy', 'sell'], help='Action: buy/sell')
        add_parser.add_argument('--price', type=float, required=True, help='Trade price')
        add_parser.add_argument('--quantity', type=int, required=True, help='Trade quantity')
        add_parser.add_argument('--fee', type=float, default=0.0, help='Transaction fee (optional)')

        # View positions command
        positions_parser = subparsers.add_parser('positions', help='View current positions')

        # View daily summary command
        daily_parser = subparsers.add_parser('daily', help='View daily summary')
        daily_parser.add_argument('--date', help='Specify date (YYYY-MM-DD), default is today')

        # View monthly summary command
        monthly_parser = subparsers.add_parser('monthly', help='View monthly summary')
        monthly_parser.add_argument('--year', type=int, help='Specify year, default is current year')
        monthly_parser.add_argument('--month', type=int, help='Specify month, default is current month')

        # Export data command
        export_parser = subparsers.add_parser('export', help='Export trade data')
        export_parser.add_argument('--format', choices=['csv'], default='csv', help='Export format')
        export_parser.add_argument('--filename', help='Export filename (optional)')

        # View all trades command
        trades_parser = subparsers.add_parser('trades', help='View all trade records')

        # Clear data command
        clear_parser = subparsers.add_parser('clear', help='Clear all data')
        clear_parser.add_argument('--confirm', action='store_true', help='Confirm clear operation')

        # Backup data command
        backup_parser = subparsers.add_parser('backup', help='Backup data')

        return parser

    def run(self):
        """Run CLI"""
        if len(sys.argv) == 1:
            self.parser.print_help()
            return

        args = self.parser.parse_args()

        if args.command == 'add':
            self._handle_add(args)
        elif args.command == 'positions':
            self._handle_positions()
        elif args.command == 'daily':
            self._handle_daily(args)
        elif args.command == 'monthly':
            self._handle_monthly(args)
        elif args.command == 'export':
            self._handle_export(args)
        elif args.command == 'trades':
            self._handle_trades()
        elif args.command == 'clear':
            self._handle_clear(args)
        elif args.command == 'backup':
            self._handle_backup()
        else:
            self.parser.print_help()

    def _handle_add(self, args):
        """Handle add trade record"""
        success = self.tracker.add_trade(
            stock_code=args.code,
            stock_name=args.name,
            action=args.action,
            price=args.price,
            quantity=args.quantity,
            fee=args.fee
        )
        if not success:
            print("Failed to add trade record")

    def _handle_positions(self):
        """Handle view positions"""
        positions = self.tracker.get_position_summary()

        if not positions:
            print("No current positions")
            return

        print("\n=== Current Positions ===")
        print(f"{'Stock Code':<10} {'Stock Name':<15} {'Quantity':<10} {'Avg Cost':<12} {'Total Cost':<12}")
        print("-" * 70)

        total_cost = 0
        for pos in positions:
            print(f"{pos['Stock Code']:<10} {pos['Stock Name']:<15} {pos['Quantity']:<10} {pos['Avg Cost']:<12} {pos['Total Cost']:<12}")
            # Extract total cost value for summary
            cost_str = pos['Total Cost'].replace('$', '').replace(',', '')
            total_cost += float(cost_str)

        print("-" * 70)
        print(f"Total Investment: {format_currency(total_cost)}")

    def _handle_daily(self, args):
        """Handle daily summary"""
        summary = self.tracker.get_daily_summary(args.date)

        print(f"\n=== Daily Summary - {summary['date']} ===")
        print(f"Total Trades: {summary['total_trades']}")
        print(f"Buy Trades: {summary['buy_trades']}")
        print(f"Sell Trades: {summary['sell_trades']}")
        print(f"Total Buy Amount: {format_currency(summary['total_buy_amount'])}")
        print(f"Total Sell Amount: {format_currency(summary['total_sell_amount'])}")
        print(f"Net Amount: {format_currency(summary['net_amount'])}")

    def _handle_monthly(self, args):
        """Handle monthly summary"""
        summary = self.tracker.get_monthly_summary(args.year, args.month)

        month_str = f"{summary['year']}-{summary['month']:02d}"
        print(f"\n=== Monthly Summary - {month_str} ===")
        print(f"Total Trades: {summary['total_trades']}")
        print(f"Buy Trades: {summary['buy_trades']}")
        print(f"Sell Trades: {summary['sell_trades']}")
        print(f"Total Buy Amount: {format_currency(summary['total_buy_amount'])}")
        print(f"Total Sell Amount: {format_currency(summary['total_sell_amount'])}")
        print(f"Net Amount: {format_currency(summary['net_amount'])}")

    def _handle_export(self, args):
        """Handle export data"""
        if args.format == 'csv':
            filename = self.tracker.export_trades_to_csv(args.filename)
            print(f"Data exported to: {filename}")

    def _handle_trades(self):
        """Handle view all trades"""
        trades = self.tracker.get_all_trades()

        if not trades:
            print("No trade records")
            return

        print("\n=== All Trade Records ===")
        print(f"{'Date':<12} {'Stock Code':<10} {'Stock Name':<15} {'Action':<8} {'Price':<10} {'Quantity':<10} {'Amount':<12}")
        print("-" * 90)

        for trade in trades:
            action_str = "Buy" if trade['action'] == 'buy' else "Sell"
            amount = trade['price'] * trade['quantity']
            print(f"{trade['date']:<12} {trade['stock_code']:<10} {trade['stock_name']:<15} {action_str:<8} "
                  f"{format_currency(trade['price']):<10} {trade['quantity']:<10} {format_currency(amount):<12}")

        print(f"\nTotal Records: {len(trades)}")

    def _handle_clear(self, args):
        """Handle clear data"""
        if not args.confirm:
            print("Warning: This operation will clear all trade records and position data!")
            print("To confirm, please add --confirm parameter")
            return

        confirm = input("Confirm clear all data? (y/N): ")
        if confirm.lower() == 'y':
            self.tracker.clear_all_data()
        else:
            print("Operation cancelled")

    def _handle_backup(self):
        """Handle data backup"""
        backup_dir = self.tracker.storage.backup_data()
        if backup_dir:
            print(f"Data backed up to: {backup_dir}")
        else:
            print("Backup failed")

def main():
    """Main function"""
    cli = CLI()
    cli.run()

if __name__ == "__main__":
    main()