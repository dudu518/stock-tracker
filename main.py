#!/usr/bin/env python3
"""
股票操作记录工具 - 主程序入口

功能：
- 记录股票买入/卖出操作
- 自动计算持仓和盈亏
- 生成日报/月报统计
- 数据导出和备份
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cli import main

if __name__ == "__main__":
    main()