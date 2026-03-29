import csv
import os
from datetime import datetime
from typing import List, Dict

def generate_id() -> str:
    """生成唯一ID"""
    return datetime.now().strftime("%Y%m%d%H%M%S%f")

def format_currency(amount: float) -> str:
    """Format currency display"""
    return f"${amount:,.2f}"

def format_percentage(rate: float) -> str:
    """格式化百分比显示"""
    return f"{rate:.2f}%"

def validate_stock_code(code: str) -> bool:
    """验证股票代码格式"""
    # 简单的股票代码验证（6位数字）
    return code.isdigit() and len(code) == 6

def validate_positive_number(value: float, field_name: str) -> bool:
    """验证正数"""
    if value <= 0:
        print(f"错误: {field_name}必须大于0")
        return False
    return True

def export_to_csv(data: List[Dict], filename: str, fieldnames: List[str] = None):
    """导出数据到CSV文件"""
    if not data:
        print("没有数据可导出")
        return

    try:
        # 如果没有指定字段名，使用数据中的键
        if fieldnames is None:
            fieldnames = list(data[0].keys())

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)

        print(f"数据已导出到: {filename}")
    except Exception as e:
        print(f"导出CSV失败: {e}")

def get_current_date() -> str:
    """获取当前日期字符串"""
    return datetime.now().strftime("%Y-%m-%d")

def get_current_datetime() -> str:
    """获取当前日期时间字符串"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def parse_date(date_str: str) -> datetime:
    """解析日期字符串"""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        try:
            return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            raise ValueError(f"无效的日期格式: {date_str}")

def calculate_profit_loss(buy_price: float, sell_price: float, quantity: int) -> float:
    """计算盈亏金额"""
    return (sell_price - buy_price) * quantity

def calculate_profit_loss_rate(buy_price: float, sell_price: float) -> float:
    """计算盈亏率"""
    if buy_price == 0:
        return 0.0
    return ((sell_price - buy_price) / buy_price) * 100