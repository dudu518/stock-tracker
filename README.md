# 股票操作记录工具

一个简单易用的股票交易记录和统计工具，帮助您跟踪股票操作、管理持仓和分析交易数据。

## 功能特性

- ✅ **交易记录**：记录买入/卖出操作，包括股票代码、价格、数量、手续费等
- ✅ **持仓管理**：自动计算持仓数量、平均成本、总成本
- ✅ **统计分析**：生成日报、月报，统计交易次数和金额
- ✅ **数据导出**：支持CSV格式导出，便于Excel分析
- ✅ **数据备份**：自动备份数据文件，防止数据丢失
- ✅ **命令行界面**：简洁易用的CLI操作界面

## 安装使用

### 环境要求
- Python 3.6+
- 无需额外依赖库

### 快速开始

1. **进入项目目录**
```bash
cd /c/Users/win/stock_tracker
```

2. **添加交易记录**
```bash
# 买入操作
python main.py add --code 000001 --name 平安银行 --action buy --price 12.5 --quantity 1000

# 卖出操作
python main.py add --code 000001 --name 平安银行 --action sell --price 13.0 --quantity 500
```

3. **查看持仓**
```bash
python main.py positions
```

4. **查看日报统计**
```bash
python main.py daily
# 或指定日期
python main.py daily --date 2024-01-15
```

5. **查看月报统计**
```bash
python main.py monthly
# 或指定年月
python main.py monthly --year 2024 --month 1
```

6. **导出数据**
```bash
python main.py export --format csv
# 或指定文件名
python main.py export --format csv --filename my_trades.csv
```

7. **查看所有交易记录**
```bash
python main.py trades
```

8. **备份数据**
```bash
python main.py backup
```

## 命令详解

### add - 添加交易记录
```bash
python main.py add --code <股票代码> --name <股票名称> --action <buy/sell> --price <价格> --quantity <数量> [--fee <手续费>]
```

**参数说明：**
- `--code`: 股票代码（6位数字）
- `--name`: 股票名称
- `--action`: 操作类型（buy=买入，sell=卖出）
- `--price`: 交易价格
- `--quantity`: 交易数量
- `--fee`: 手续费（可选，默认为0）

### positions - 查看持仓
```bash
python main.py positions
```

显示当前所有持仓股票的详细信息，包括持有数量、平均成本、总成本等。

### daily - 日报统计
```bash
python main.py daily [--date <日期>]
```

显示指定日期的交易统计，包括交易次数、买入卖出金额、净交易额等。

### monthly - 月报统计
```bash
python main.py monthly [--year <年份>] [--month <月份>]
```

显示指定年月的交易统计。

### export - 导出数据
```bash
python main.py export --format <格式> [--filename <文件名>]
```

目前支持CSV格式导出。

### trades - 查看所有交易
```bash
python main.py trades
```

显示所有历史交易记录。

### backup - 数据备份
```bash
python main.py backup
```

备份所有数据文件到独立的备份目录。

### clear - 清空数据
```bash
python main.py clear --confirm
```

⚠️ **谨慎使用**：此操作将清空所有交易记录和持仓数据。

## 数据存储

- **交易记录**: `data/trades.json`
- **持仓数据**: `data/positions.json`
- **导出文件**: 当前目录下的CSV文件
- **备份文件**: `data_backup_YYYYMMDD_HHMMSS/` 目录

## 示例

```bash
# 添加几笔交易
python main.py add --code 000001 --name 平安银行 --action buy --price 12.5 --quantity 1000
python main.py add --code 600000 --name 浦发银行 --action buy --price 8.2 --quantity 2000
python main.py add --code 000001 --name 平安银行 --action sell --price 13.0 --quantity 500

# 查看持仓
python main.py positions

# 查看今日统计
python main.py daily

# 导出数据
python main.py export --format csv
```

## 注意事项

1. 股票代码必须为6位数字
2. 价格和数量必须为正数
3. 建议定期使用 `backup` 命令备份数据
4. 使用 `clear` 命令前请确保已备份重要数据

## 许可证

MIT License