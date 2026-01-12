"""
交易记录数据模型
"""
from dataclasses import dataclass
from typing import List, Literal
from models.stock_model import StockRecord

TradeType = Literal['buy', 'sell']


@dataclass
class TradeRecord:
    """
    交易记录数据模型
    """
    id: str
    date: str  # 格式: YYYY-MM-DD
    stock_id: str  # 关联的选股记录ID
    code: str  # 股票代码
    name: str  # 股票名称
    type: TradeType  # 交易类型：买入或卖出
    price: float  # 交易价格
    quantity: int  # 交易数量（股）
    amount: float  # 交易金额（买入为正，卖出为负）
    comment: str  # 备注
    images: List[str]  # 图片列表（base64或文件路径）

    @classmethod
    def from_dict(cls, data: dict) -> 'TradeRecord':
        """从字典创建TradeRecord对象"""
        # TODO: 实现从字典创建对象的逻辑
        pass

    def to_dict(self) -> dict:
        """转换为字典"""
        # TODO: 实现转换为字典的逻辑
        pass

    def validate(self) -> bool:
        """验证数据有效性"""
        # TODO: 实现数据验证逻辑
        # 1. 验证必填字段
        # 2. 验证日期格式
        # 3. 验证交易类型（buy/sell）
        # 4. 验证价格和数量（必须大于0）
        # 5. 验证金额计算是否正确
        # 6. 验证stock_id是否存在
        pass

    def calculate_amount(self) -> float:
        """计算交易金额"""
        # TODO: 实现金额计算逻辑
        # 买入：price * quantity
        # 卖出：-(price * quantity)
        pass


# TODO: 实现数据持久化相关的方法
# 1. 保存到文件（JSON/SQLite）
# 2. 从文件读取
# 3. 数据查询方法（按日期、按股票、按类型等）
# 4. 数据统计方法（买入总额、卖出总额、净交易额等）
# 5. 关联查询方法（根据stock_id查询相关交易）
