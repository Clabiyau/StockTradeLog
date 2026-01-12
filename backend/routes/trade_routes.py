"""
交易记录相关的API路由
"""
from flask import Blueprint, request, jsonify
from utils.db_storage import (
    create_trade, get_trade, get_trades, update_trade, delete_trade,
    get_trade_statistics,
    create_evaluation, get_evaluation, get_evaluations_by_trade,
    update_evaluation, delete_evaluation
)
from utils.db_storage import get_stocks

bp = Blueprint('trades', __name__)


@bp.route('', methods=['GET'])
def get_trades_route():
    """获取交易记录列表"""
    try:
        date = request.args.get('date')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        trade_type = request.args.get('type')
        code = request.args.get('code')
        
        records = get_trades(
            date=date,
            start_date=start_date,
            end_date=end_date,
            trade_type=trade_type,
            code=code
        )
        return jsonify(records), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/<int:trade_id>', methods=['GET'])
def get_trade_route(trade_id):
    """获取单个交易记录详情"""
    try:
        record = get_trade(trade_id)
        if record:
            return jsonify(record), 200
        return jsonify({'error': '记录不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('', methods=['POST'])
def create_trade_route():
    """创建新的交易记录"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求体不能为空'}), 400
        
        # 验证必填字段
        required_fields = ['code', 'name', 'type', 'price', 'trade_quantity', 'quantity', 'amount']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'缺少必填字段: {field}'}), 400
        
        # 验证交易类型
        if data.get('type') not in ['buy', 'sell']:
            return jsonify({'error': '交易类型必须是buy或sell'}), 400
        
        # 验证数值
        if data.get('price', 0) <= 0 or data.get('trade_quantity', 0) <= 0:
            return jsonify({'error': '价格和交易数量必须大于0'}), 400
        
        # 创建记录
        record = create_trade({
            'date': data.get('date'),
            'code': data.get('code'),
            'name': data.get('name'),
            'type': data.get('type'),
            'price': float(data.get('price')),
            'trade_quantity': int(data.get('trade_quantity')),
            'quantity': int(data.get('quantity')),
            'amount': float(data.get('amount'))
        })
        
        if record:
            return jsonify(record), 201
        return jsonify({'error': '创建失败'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/<int:trade_id>', methods=['PUT'])
def update_trade_route(trade_id):
    """更新交易记录"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求体不能为空'}), 400
        
        if update_trade(trade_id, data):
            record = get_trade(trade_id)
            return jsonify(record), 200
        return jsonify({'error': '更新失败，记录可能不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/<int:trade_id>', methods=['DELETE'])
def delete_trade_route(trade_id):
    """删除交易记录"""
    try:
        if delete_trade(trade_id):
            return jsonify({'message': '删除成功'}), 200
        return jsonify({'error': '删除失败，记录可能不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/statistics', methods=['GET'])
def get_trade_statistics_route():
    """获取交易统计信息"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        code = request.args.get('code')
        
        stats = get_trade_statistics(start_date=start_date, end_date=end_date, code=code)
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/analysis', methods=['GET'])
def get_trade_analysis_route():
    """获取交易分析数据"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # 获取选股记录和交易记录
        stocks = get_stocks(start_date=start_date, end_date=end_date)
        trades = get_trades(start_date=start_date, end_date=end_date)
        
        # 按日期分组
        from collections import defaultdict
        grouped = defaultdict(lambda: {'stocks': [], 'trades': []})
        
        for stock in stocks:
            grouped[stock['date']]['stocks'].append(stock)
        
        for trade in trades:
            grouped[trade['date']]['trades'].append(trade)
        
        # 转换为列表并排序
        result = [
            {
                'date': date,
                'stocks': data['stocks'],
                'trades': data['trades']
            }
            for date, data in sorted(grouped.items(), reverse=True)
        ]
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ========== 交易评价相关路由 ==========

@bp.route('/<int:trade_id>/evaluations', methods=['GET'])
def get_trade_evaluations_route(trade_id):
    """获取指定交易的所有评价"""
    try:
        evaluations = get_evaluations_by_trade(trade_id)
        return jsonify(evaluations), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/<int:trade_id>/evaluations', methods=['POST'])
def create_trade_evaluation_route(trade_id):
    """为指定交易创建评价"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求体不能为空'}), 400
        
        # 验证交易是否存在
        trade = get_trade(trade_id)
        if not trade:
            return jsonify({'error': '交易记录不存在'}), 404
        
        # 创建评价
        evaluation = create_evaluation({
            'trade_id': trade_id,
            'thinking': data.get('thinking', ''),
            'reflection': data.get('reflection', '')
        })
        
        if evaluation:
            return jsonify(evaluation), 201
        return jsonify({'error': '创建失败'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/evaluations/<int:evaluation_id>', methods=['GET'])
def get_evaluation_route(evaluation_id):
    """获取单个交易评价"""
    try:
        evaluation = get_evaluation(evaluation_id)
        if evaluation:
            return jsonify(evaluation), 200
        return jsonify({'error': '评价不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/evaluations/<int:evaluation_id>', methods=['PUT'])
def update_evaluation_route(evaluation_id):
    """更新交易评价"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求体不能为空'}), 400
        
        if update_evaluation(evaluation_id, data):
            evaluation = get_evaluation(evaluation_id)
            return jsonify(evaluation), 200
        return jsonify({'error': '更新失败，评价可能不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/evaluations/<int:evaluation_id>', methods=['DELETE'])
def delete_evaluation_route(evaluation_id):
    """删除交易评价"""
    try:
        if delete_evaluation(evaluation_id):
            return jsonify({'message': '删除成功'}), 200
        return jsonify({'error': '删除失败，评价可能不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
