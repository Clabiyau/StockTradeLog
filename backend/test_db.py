"""
数据库测试脚本
用于测试数据库的基本功能
"""
from database.db import Database
from utils.db_storage import create_stock, create_trade, get_stocks, get_trades

def test_database():
    """测试数据库功能"""
    print("=" * 50)
    print("开始测试数据库功能")
    print("=" * 50)
    
    # 测试创建选股记录
    print("\n1. 测试创建选股记录...")
    stock_data = {
        'date': '2024-01-01',
        'code': '000001',
        'name': '平安银行',
        'comment': '这是一条测试选股记录',
        'images': []
    }
    stock = create_stock(stock_data)
    if stock:
        print(f"✓ 选股记录创建成功，ID: {stock['id']}")
        stock_id = stock['id']
    else:
        print("✗ 选股记录创建失败")
        return
    
    # 测试查询选股记录
    print("\n2. 测试查询选股记录...")
    stocks = get_stocks(date='2024-01-01')
    print(f"✓ 查询到 {len(stocks)} 条选股记录")
    if stocks:
        print(f"  第一条记录: {stocks[0]['code']} - {stocks[0]['name']}")
    
    # 测试创建交易记录
    print("\n3. 测试创建交易记录...")
    trade_data = {
        'date': '2024-01-01',
        'stock_id': stock_id,
        'code': '000001',
        'name': '平安银行',
        'type': 'buy',
        'price': 10.50,
        'quantity': 100,
        'amount': 1050.0,
        'comment': '这是一条测试买入记录',
        'images': []
    }
    trade = create_trade(trade_data)
    if trade:
        print(f"✓ 交易记录创建成功，ID: {trade['id']}")
        trade_id = trade['id']
    else:
        print("✗ 交易记录创建失败")
        return
    
    # 测试查询交易记录
    print("\n4. 测试查询交易记录...")
    trades = get_trades(date='2024-01-01')
    print(f"✓ 查询到 {len(trades)} 条交易记录")
    if trades:
        print(f"  第一条记录: {trades[0]['type']} {trades[0]['quantity']}股 @ ¥{trades[0]['price']}")
    
    # 测试统计功能
    print("\n5. 测试统计功能...")
    from utils.db_storage import get_trade_statistics
    stats = get_trade_statistics(start_date='2024-01-01', end_date='2024-01-31')
    print(f"✓ 统计信息:")
    print(f"  总交易数: {stats['total_count']}")
    print(f"  买入数: {stats['buy_count']}")
    print(f"  卖出数: {stats['sell_count']}")
    print(f"  买入总额: ¥{stats['total_buy_amount']:.2f}")
    print(f"  卖出总额: ¥{stats['total_sell_amount']:.2f}")
    print(f"  净交易额: ¥{stats['net_amount']:.2f}")
    
    print("\n" + "=" * 50)
    print("数据库测试完成！")
    print("=" * 50)

if __name__ == '__main__':
    test_database()
