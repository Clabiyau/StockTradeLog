# 数据库说明文档

## 数据库结构

使用SQLite数据库，数据库文件位置：`backend/data/sqlite3/stock_trade_log.db`

### 表结构

#### 1. stocks 表（选股记录表）

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | TEXT | 主键，唯一标识符 |
| date | TEXT | 日期，格式：YYYY-MM-DD |
| code | TEXT | 股票代码 |
| name | TEXT | 股票名称 |
| comment | TEXT | 评价/备注 |
| images | TEXT | JSON格式的图片路径列表 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

**索引：**
- `idx_stocks_date`: 按日期查询
- `idx_stocks_code`: 按股票代码查询

#### 2. trades 表（交易记录表）

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | TEXT | 主键，唯一标识符 |
| date | TEXT | 日期，格式：YYYY-MM-DD |
| stock_id | TEXT | 关联的选股记录ID（外键） |
| code | TEXT | 股票代码 |
| name | TEXT | 股票名称 |
| type | TEXT | 交易类型：'buy'（买入）或 'sell'（卖出） |
| price | REAL | 交易价格（必须>0） |
| quantity | INTEGER | 交易数量，单位：股（必须>0） |
| amount | REAL | 交易金额（买入为正，卖出为负） |
| comment | TEXT | 备注 |
| images | TEXT | JSON格式的图片路径列表 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

**索引：**
- `idx_trades_date`: 按日期查询
- `idx_trades_stock_id`: 按选股记录ID查询
- `idx_trades_type`: 按交易类型查询
- `idx_trades_code`: 按股票代码查询

**外键约束：**
- `stock_id` 引用 `stocks(id)`，级联删除（删除选股记录时，关联的交易记录自动删除）

## 数据库操作

### 初始化数据库

运行初始化脚本：

```bash
cd backend
python database/init_db.py
```

或者在首次运行Flask应用时，数据库会自动创建。

### 使用数据库类

```python
from database.db import db

# 创建选股记录
stock_data = {
    'id': 'unique-id',
    'date': '2024-01-01',
    'code': '000001',
    'name': '平安银行',
    'comment': '评价内容',
    'images': ['path/to/image1.jpg', 'path/to/image2.jpg']
}
db.create_stock(stock_data)

# 查询选股记录
stocks = db.get_stocks(date='2024-01-01')
stocks = db.get_stocks(start_date='2024-01-01', end_date='2024-01-31')

# 创建交易记录
trade_data = {
    'id': 'unique-id',
    'date': '2024-01-01',
    'stock_id': 'stock-id',
    'code': '000001',
    'name': '平安银行',
    'type': 'buy',
    'price': 10.50,
    'quantity': 100,
    'amount': 1050.0,
    'comment': '买入备注',
    'images': []
}
db.create_trade(trade_data)

# 查询交易记录
trades = db.get_trades(date='2024-01-01', trade_type='buy')

# 获取统计信息
stats = db.get_trade_statistics(start_date='2024-01-01', end_date='2024-01-31')
```

### 使用存储工具

推荐使用 `utils/db_storage.py` 中的函数，它们会自动处理ID生成等逻辑：

```python
from utils.db_storage import create_stock, get_stocks, create_trade

# 创建选股记录（不需要手动生成ID）
stock_data = {
    'date': '2024-01-01',
    'code': '000001',
    'name': '平安银行',
    'comment': '评价内容',
    'images': []
}
stock = create_stock(stock_data)  # 自动生成ID并返回完整记录

# 创建交易记录
trade_data = {
    'date': '2024-01-01',
    'stock_id': stock['id'],
    'code': '000001',
    'name': '平安银行',
    'type': 'buy',
    'price': 10.50,
    'quantity': 100,
    'amount': 1050.0,
    'comment': '',
    'images': []
}
trade = create_trade(trade_data)
```

## 数据备份

SQLite数据库文件可以直接复制备份：

```bash
# 备份数据库
cp backend/data/sqlite3/stock_trade_log.db backend/data/sqlite3/stock_trade_log.db.backup

# 恢复数据库
cp backend/data/sqlite3/stock_trade_log.db.backup backend/data/sqlite3/stock_trade_log.db
```

## 注意事项

1. **图片存储**：图片路径以JSON格式存储在数据库中，实际图片文件需要单独管理
2. **外键约束**：删除选股记录时，关联的交易记录会自动删除
3. **日期格式**：统一使用 'YYYY-MM-DD' 格式
4. **金额计算**：买入金额为正数，卖出金额为负数
5. **数据验证**：数据库层面有基本的约束（价格>0，数量>0，类型只能是buy/sell）
