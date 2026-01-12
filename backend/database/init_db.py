"""
数据库初始化脚本
用于创建数据库和表结构
"""
from database.db import Database
from pathlib import Path

def init_database():
    """初始化数据库"""
    from config import config
    db_path_str = config.get_database_path()
    db_path = Path(db_path_str)
    db_exists = db_path.exists()
    
    db = Database(auto_init=False)

    if db_exists:
        print(f"✓ 数据库文件已存在: {db.db_path}")
        print("  正在检查表结构...")
    else:
        print(f"✓ 正在创建新数据库: {db.db_path}")
        print("  正在创建表结构...")
    
    db._init_database()
    
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]

    print("\n数据库表结构:")
    if 'stocks' in tables:
        print("  ✓ stocks (选股记录表) - 已存在")
    else:
        print("  ✗ stocks (选股记录表) - 创建失败")

    if 'trades' in tables:
        print("  ✓ trades (交易记录表) - 已存在")
    else:
        print("  ✗ trades (交易记录表) - 创建失败")
    
    if 'trade_evaluations' in tables:
        print("  ✓ trade_evaluations (交易评价表) - 已存在")
    else:
        print("  ✗ trade_evaluations (交易评价表) - 创建失败")
    
    if db_exists:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM stocks")
            stock_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM trades")
            trade_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM trade_evaluations")
            evaluation_count = cursor.fetchone()[0]
        
        if stock_count > 0 or trade_count > 0 or evaluation_count > 0:
            print(f"\n当前数据:")
            print(f"  - 选股记录: {stock_count} 条")
            print(f"  - 交易记录: {trade_count} 条")
            print(f"  - 交易评价: {evaluation_count} 条")
            print("\n 注意: 数据库已包含数据，初始化过程不会删除任何现有数据")
    
    print("\n数据库初始化完成！")
    print("提示: 可以安全地多次运行此脚本，不会影响已有数据")

if __name__ == '__main__':
    init_database()
