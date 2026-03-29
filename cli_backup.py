import argparse
import sys
from datetime import datetime
from tracker import StockTracker
from utils import format_currency, format_percentage

class CLI:
    """命令行界面类"""

    def __init__(self):
        self.tracker = StockTracker()
        self.parser = self._setup_parser()

    def _setup_parser(self):
        """设置命令行参数解析器"""
        parser = argparse.ArgumentParser(description='股票操作记录工具')
        subparsers = parser.add_subparsers(dest='command', help='可用命令')

        # 添加交易记录命令
        add_parser = subparsers.add_parser('add', help='添加交易记录')
        add_parser.add_argument('--code', required=True, help='股票代码（6位数字）')
        add_parser.add_argument('--name', required=True, help='股票名称')
        add_parser.add_argument('--action', required=True, choices=['buy', 'sell'], help='操作类型：buy/sell')
        add_parser.add_argument('--price', type=float, required=True, help='交易价格')
        add_parser.add_argument('--quantity', type=int, required=True, help='交易数量')
        add_parser.add_argument('--fee', type=float, default=0.0, help='手续费（可选）')

        # 查看持仓命令
        positions_parser = subparsers.add_parser('positions', help='查看当前持仓')

        # 查看日报命令
        daily_parser = subparsers.add_parser('daily', help='查看日报统计')
        daily_parser.add_argument('--date', help='指定日期（格式：YYYY-MM-DD），默认为今天')

        # 查看月报命令
        monthly_parser = subparsers.add_parser('monthly', help='查看月报统计')
        monthly_parser.add_argument('--year', type=int, help='指定年份，默认为当前年份')
        monthly_parser.add_argument('--month', type=int, help='指定月份，默认为当前月份')

        # 导出数据命令
        export_parser = subparsers.add_parser('export', help='导出交易数据')
        export_parser.add_argument('--format', choices=['csv'], default='csv', help='导出格式')
        export_parser.add_argument('--filename', help='导出文件名（可选）')

        # 查看所有交易记录命令
        trades_parser = subparsers.add_parser('trades', help='查看所有交易记录')

        # 清空数据命令
        clear_parser = subparsers.add_parser('clear', help='清空所有数据')
        clear_parser.add_argument('--confirm', action='store_true', help='确认清空操作')

        # 备份数据命令
        backup_parser = subparsers.add_parser('backup', help='备份数据')

        return parser

    def run(self):
        """运行CLI"""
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
        """处理添加交易记录"""
        success = self.tracker.add_trade(
            stock_code=args.code,
            stock_name=args.name,
            action=args.action,
            price=args.price,
            quantity=args.quantity,
            fee=args.fee
        )
        if not success:
            print("添加交易记录失败")

    def _handle_positions(self):
        """处理查看持仓"""
        positions = self.tracker.get_position_summary()

        if not positions:
            print("当前没有持仓")
            return

        print("\n=== 当前持仓 ===")
        print(f"{'股票代码':<10} {'股票名称':<10} {'持有数量':<10} {'平均成本':<12} {'总成本':<12}")
        print("-" * 60)

        total_cost = 0
        for pos in positions:
            print(f"{pos['股票代码']:<10} {pos['股票名称']:<10} {pos['持有数量']:<10} {pos['平均成本']:<12} {pos['总成本']:<12}")
            # 提取总成本数值进行汇总
            cost_str = pos['总成本'].replace('¥', '').replace(',', '')
            total_cost += float(cost_str)

        print("-" * 60)
        print(f"总投入资金: {format_currency(total_cost)}")

    def _handle_daily(self, args):
        """处理查看日报"""
        summary = self.tracker.get_daily_summary(args.date)

        print(f"\n=== {summary['date']} 交易日报 ===")
        print(f"总交易次数: {summary['total_trades']}")
        print(f"买入次数: {summary['buy_trades']}")
        print(f"卖出次数: {summary['sell_trades']}")
        print(f"买入总金额: {format_currency(summary['total_buy_amount'])}")
        print(f"卖出总金额: {format_currency(summary['total_sell_amount'])}")
        print(f"净交易额: {format_currency(summary['net_amount'])}")

    def _handle_monthly(self, args):
        """处理查看月报"""
        summary = self.tracker.get_monthly_summary(args.year, args.month)

        month_str = f"{summary['year']}年{summary['month']}月"
        print(f"\n=== {month_str} 交易月报 ===")
        print(f"总交易次数: {summary['total_trades']}")
        print(f"买入次数: {summary['buy_trades']}")
        print(f"卖出次数: {summary['sell_trades']}")
        print(f"买入总金额: {format_currency(summary['total_buy_amount'])}")
        print(f"卖出总金额: {format_currency(summary['total_sell_amount'])}")
        print(f"净交易额: {format_currency(summary['net_amount'])}")

    def _handle_export(self, args):
        """处理导出数据"""
        if args.format == 'csv':
            filename = self.tracker.export_trades_to_csv(args.filename)
            print(f"数据已导出到: {filename}")

    def _handle_trades(self):
        """处理查看所有交易记录"""
        trades = self.tracker.get_all_trades()

        if not trades:
            print("暂无交易记录")
            return

        print("\n=== 所有交易记录 ===")
        print(f"{'日期':<12} {'股票代码':<8} {'股票名称':<10} {'操作':<6} {'价格':<10} {'数量':<8} {'金额':<12}")
        print("-" * 80)

        for trade in trades:
            action_str = "买入" if trade['action'] == 'buy' else "卖出"
            amount = trade['price'] * trade['quantity']
            print(f"{trade['date']:<12} {trade['stock_code']:<8} {trade['stock_name']:<10} {action_str:<6} "
                  f"{format_currency(trade['price']):<10} {trade['quantity']:<8} {format_currency(amount):<12}")

        print(f"\n总交易记录数: {len(trades)}")

    def _handle_clear(self, args):
        """处理清空数据"""
        if not args.confirm:
            print("警告: 此操作将清空所有交易记录和持仓数据！")
            print("如需确认，请添加 --confirm 参数")
            return

        confirm = input("确认清空所有数据？(y/N): ")
        if confirm.lower() == 'y':
            self.tracker.clear_all_data()
        else:
            print("操作已取消")

    def _handle_backup(self):
        """处理数据备份"""
        backup_dir = self.tracker.storage.backup_data()
        if backup_dir:
            print(f"数据已备份到: {backup_dir}")
        else:
            print("备份失败")

def main():
    """主函数"""
    cli = CLI()
    cli.run()

if __name__ == "__main__":
    main()