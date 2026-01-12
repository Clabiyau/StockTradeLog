"""
选股记录相关的API路由
"""
from flask import Blueprint, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from utils.db_storage import (
    create_stock, get_stock, get_stocks, update_stock, delete_stock,
    get_stock_statistics
)
from utils.image_storage import save_image_file, get_image_full_path, delete_image_file, move_images_to_new_date
from config import config
import os

bp = Blueprint('stocks', __name__)


@bp.route('', methods=['GET'])
def get_stocks_route():
    """获取选股记录列表"""
    try:
        date = request.args.get('date')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        code = request.args.get('code')
        
        records = get_stocks(
            date=date,
            start_date=start_date,
            end_date=end_date,
            code=code
        )
        return jsonify(records), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/<int:stock_id>', methods=['GET'])
def get_stock_route(stock_id):
    """获取单个选股记录详情"""
    try:
        record = get_stock(stock_id)
        if record:
            return jsonify(record), 200
        return jsonify({'error': '记录不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('', methods=['POST'])
def create_stock_route():
    """创建新的选股记录（支持文件上传）"""
    try:
        # 检查是否是multipart/form-data（文件上传）
        if request.content_type and 'multipart/form-data' in request.content_type:
            date = request.form.get('date')
            code = request.form.get('code')
            name = request.form.get('name')
            comment = request.form.get('comment', '')
            
            # 验证必填字段
            if not code or not name:
                return jsonify({'error': '股票代码和名称不能为空'}), 400
            if not date:
                return jsonify({'error': '日期不能为空'}), 400
            
            # 处理上传的图片文件
            image_paths = []
            if 'images' in request.files:
                files = request.files.getlist('images')
                for idx, file in enumerate(files, start=1):
                    if file and file.filename:
                        try:
                            relative_path = save_image_file(file, date, code, idx)
                            image_paths.append(relative_path)
                        except Exception as e:
                            print(f"[ERROR] 保存图片失败: {e}")
                            # 如果图片保存失败，继续处理其他图片
            
            stock_data = {
                'date': date,
                'code': code,
                'name': name,
                'comment': comment,
                'images': image_paths
            }
        else:
            # JSON格式（兼容旧版本，但不再支持base64图片）
            data = request.get_json()
            print(f"[DEBUG] 收到创建选股记录请求: {data}")
            
            if not data:
                print("[ERROR] 请求体为空")
                return jsonify({'error': '请求体不能为空'}), 400
            
            # 验证必填字段
            if not data.get('code') or not data.get('name'):
                print(f"[ERROR] 必填字段缺失: code={data.get('code')}, name={data.get('name')}")
                return jsonify({'error': '股票代码和名称不能为空'}), 400
            
            if not data.get('date'):
                print(f"[ERROR] 日期字段缺失: date={data.get('date')}")
                return jsonify({'error': '日期不能为空'}), 400
            
            # 如果传入了images，应该是文件路径列表，而不是base64
            stock_data = {
                'date': data.get('date'),
                'code': data.get('code'),
                'name': data.get('name'),
                'comment': data.get('comment', ''),
                'images': data.get('images', [])  # 应该是文件路径列表
            }
        
        print(f"[DEBUG] 准备创建记录: {stock_data}")
        
        record = create_stock(stock_data)
        
        if record:
            print(f"[SUCCESS] 创建成功: {record}")
            return jsonify(record), 201
        else:
            print("[ERROR] create_stock返回None")
            return jsonify({'error': '创建失败，请查看后端日志'}), 500
    except Exception as e:
        print(f"[ERROR] 创建选股记录异常: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500


@bp.route('/<int:stock_id>', methods=['PUT'])
def update_stock_route(stock_id):
    """更新选股记录（支持文件上传）"""
    try:
        # 获取现有记录
        existing_record = get_stock(stock_id)
        if not existing_record:
            return jsonify({'error': '记录不存在'}), 404
        
        # 检查是否是multipart/form-data（文件上传）
        if request.content_type and 'multipart/form-data' in request.content_type:
            date = request.form.get('date') or existing_record['date']
            code = request.form.get('code') or existing_record['code']
            name = request.form.get('name') or existing_record['name']
            comment = request.form.get('comment', existing_record.get('comment', ''))
            
            # 处理上传的图片文件
            new_image_paths = []
            if 'images' in request.files:
                files = request.files.getlist('images')
                for idx, file in enumerate(files, start=1):
                    if file and file.filename:
                        try:
                            relative_path = save_image_file(file, date, code, idx)
                            new_image_paths.append(relative_path)
                        except Exception as e:
                            print(f"[ERROR] 保存图片失败: {e}")
            
            # 获取旧日期
            old_date = existing_record['date']
            existing_images = existing_record.get('images', [])
            
            # 如果日期改变了，需要移动现有图片文件
            if old_date != date and existing_images:
                print(f"[DEBUG] 日期改变，移动图片: {old_date} -> {date}")
                # 移动图片文件并更新路径
                updated_image_paths = move_images_to_new_date(
                    existing_images,
                    old_date,
                    date,
                    code
                )
                # 如果有新上传的图片，添加到列表
                if new_image_paths:
                    image_paths = updated_image_paths + new_image_paths
                else:
                    image_paths = updated_image_paths
            else:
                # 日期没有改变
                if new_image_paths:
                    # 删除旧图片
                    for old_path in existing_images:
                        delete_image_file(old_path)
                    image_paths = new_image_paths
                else:
                    image_paths = existing_images
            
            stock_data = {
                'date': date,
                'code': code,
                'name': name,
                'comment': comment,
                'images': image_paths
            }
        else:
            # JSON格式
            data = request.get_json()
            if not data:
                return jsonify({'error': '请求体不能为空'}), 400
            
            # 获取新日期和旧日期
            old_date = existing_record['date']
            new_date = data.get('date', old_date)
            code = data.get('code', existing_record['code'])
            existing_images = existing_record.get('images', [])
            
            # 如果日期改变了，需要移动图片文件
            if old_date != new_date and existing_images:
                print(f"[DEBUG] 日期改变，移动图片: {old_date} -> {new_date}")
                # 移动图片文件并更新路径
                updated_image_paths = move_images_to_new_date(
                    existing_images,
                    old_date,
                    new_date,
                    code
                )
                # 使用更新后的图片路径
                image_paths = updated_image_paths
            else:
                # 日期没有改变，使用现有图片路径或前端传入的路径
                image_paths = data.get('images', existing_images)
            
            # 合并现有数据
            stock_data = {
                'date': new_date,
                'code': code,
                'name': data.get('name', existing_record['name']),
                'comment': data.get('comment', existing_record.get('comment', '')),
                'images': image_paths
            }
        
        if update_stock(stock_id, stock_data):
            record = get_stock(stock_id)
            return jsonify(record), 200
        return jsonify({'error': '更新失败，记录可能不存在'}), 404
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@bp.route('/<int:stock_id>', methods=['DELETE'])
def delete_stock_route(stock_id):
    """删除选股记录"""
    try:
        if delete_stock(stock_id):
            return jsonify({'message': '删除成功'}), 200
        return jsonify({'error': '删除失败，记录可能不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/statistics', methods=['GET'])
def get_stock_statistics_route():
    """获取选股统计信息"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        stats = get_stock_statistics(start_date=start_date, end_date=end_date)
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/images/<path:image_path>', methods=['GET'])
def get_image_route(image_path):
    """获取图片文件"""
    try:
        upload_dir = config.get_image_upload_dir()
        # image_path格式：日期/文件名，例如：2024-01-01/603083-1.jpg
        full_path = os.path.join(upload_dir, image_path)
        
        # 安全检查：确保路径在upload_dir内
        upload_dir_abs = os.path.abspath(upload_dir)
        full_path_abs = os.path.abspath(full_path)
        if not full_path_abs.startswith(upload_dir_abs):
            return jsonify({'error': '无效的图片路径'}), 400
        
        if not os.path.exists(full_path_abs):
            return jsonify({'error': '图片不存在'}), 404
        
        # 分离目录和文件名
        directory = os.path.dirname(full_path_abs)
        filename = os.path.basename(full_path_abs)
        
        return send_from_directory(directory, filename)
    except Exception as e:
        print(f"[ERROR] 获取图片失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': '获取图片失败'}), 500
