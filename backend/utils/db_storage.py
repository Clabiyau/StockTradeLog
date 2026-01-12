"""
基于数据库的数据存储工具
使用SQLite数据库存储数据
"""
from database.db import Database
from typing import List, Dict, Any, Optional
from datetime import datetime

# 创建数据库实例
db = Database()


# ========== 选股记录操作 ==========

def create_stock(stock_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    创建选股记录
    stock_data: 包含date, code, name, comment, images的字典（不需要id）
    返回: 创建成功的记录字典，包含数据库自动生成的自增id
    """
    print(f"[DEBUG] db_storage.create_stock 接收数据: {stock_data}")
    # 创建记录，返回自增ID
    stock_id = db.create_stock(stock_data)
    print(f"[DEBUG] db_storage.create_stock 返回ID: {stock_id}")
    if stock_id:
        record = db.get_stock(stock_id)
        print(f"[DEBUG] db_storage.create_stock 获取记录: {record}")
        return record
    print(f"[ERROR] db_storage.create_stock 创建失败，stock_id为None")
    return None


def get_stock(stock_id: int) -> Optional[Dict[str, Any]]:
    """获取单个选股记录"""
    return db.get_stock(stock_id)


def get_stocks(date: Optional[str] = None,
               start_date: Optional[str] = None,
               end_date: Optional[str] = None,
               code: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    获取选股记录列表
    支持多种筛选条件
    """
    return db.get_stocks(date=date, start_date=start_date, end_date=end_date, code=code)


def update_stock(stock_id: int, stock_data: Dict[str, Any]) -> bool:
    """更新选股记录"""
    return db.update_stock(stock_id, stock_data)


def delete_stock(stock_id: int) -> bool:
    """
    删除选股记录
    注意：关联的交易记录会自动删除（外键级联删除）
    """
    return db.delete_stock(stock_id)


# ========== 交易记录操作 ==========

def create_trade(trade_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    创建交易记录
    trade_data: 包含date, code, name, type, price, trade_quantity, quantity, amount的字典（不需要id）
    返回: 创建成功的记录字典，包含数据库自动生成的自增id
    """
    # 创建记录，返回自增ID
    trade_id = db.create_trade(trade_data)
    if trade_id:
        return db.get_trade(trade_id)
    return None


def get_trade(trade_id: int) -> Optional[Dict[str, Any]]:
    """获取单个交易记录"""
    return db.get_trade(trade_id)


def get_trades(date: Optional[str] = None,
               start_date: Optional[str] = None,
               end_date: Optional[str] = None,
               trade_type: Optional[str] = None,
               code: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    获取交易记录列表
    支持多种筛选条件
    """
    return db.get_trades(
        date=date,
        start_date=start_date,
        end_date=end_date,
        trade_type=trade_type,
        code=code
    )


def update_trade(trade_id: int, trade_data: Dict[str, Any]) -> bool:
    """更新交易记录"""
    return db.update_trade(trade_id, trade_data)


def delete_trade(trade_id: int) -> bool:
    """删除交易记录"""
    return db.delete_trade(trade_id)


# ========== 统计查询 ==========

def get_stock_statistics(start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
    """获取选股统计信息"""
    return db.get_stock_statistics(start_date=start_date, end_date=end_date)


def get_trade_statistics(start_date: Optional[str] = None, 
                        end_date: Optional[str] = None,
                        code: Optional[str] = None) -> Dict[str, Any]:
    """获取交易统计信息"""
    return db.get_trade_statistics(start_date=start_date, end_date=end_date, code=code)


# ========== 交易评价操作 ==========

def create_evaluation(evaluation_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    创建交易评价
    evaluation_data: 包含trade_id, thinking, reflection的字典（不需要id）
    返回: 创建成功的记录字典，包含数据库自动生成的自增id
    """
    evaluation_id = db.create_evaluation(evaluation_data)
    if evaluation_id:
        return db.get_evaluation(evaluation_id)
    return None


def get_evaluation(evaluation_id: int) -> Optional[Dict[str, Any]]:
    """获取单个交易评价"""
    return db.get_evaluation(evaluation_id)


def get_evaluations_by_trade(trade_id: int) -> List[Dict[str, Any]]:
    """获取指定交易的所有评价"""
    return db.get_evaluations_by_trade(trade_id)


def update_evaluation(evaluation_id: int, evaluation_data: Dict[str, Any]) -> bool:
    """更新交易评价"""
    return db.update_evaluation(evaluation_id, evaluation_data)


def delete_evaluation(evaluation_id: int) -> bool:
    """删除交易评价"""
    return db.delete_evaluation(evaluation_id)
