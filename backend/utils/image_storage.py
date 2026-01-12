"""
图片存储工具
处理图片文件的保存、删除等操作
"""
import os
import shutil
from pathlib import Path
from typing import List, Optional
from config import config


def get_image_upload_dir() -> str:
    """获取图片上传目录"""
    return config.get_image_upload_dir()


def save_image_file(file, date: str, code: str, index: int) -> str:
    """
    保存图片文件
    file: 上传的文件对象（Flask request.files中的文件）
    date: 日期，格式：YYYY-MM-DD
    code: 股票代码
    index: 序号（从1开始）
    返回: 保存后的文件路径（相对路径，用于存储到数据库）
    """
    upload_dir = get_image_upload_dir()
    
    # 创建日期目录
    date_dir = Path(upload_dir) / date
    date_dir.mkdir(parents=True, exist_ok=True)
    
    # 获取原文件扩展名
    original_filename = file.filename
    if original_filename:
        ext = Path(original_filename).suffix.lower()
        # 如果没有扩展名，尝试从content_type推断
        if not ext:
            content_type = file.content_type or ''
            if 'jpeg' in content_type or 'jpg' in content_type:
                ext = '.jpg'
            elif 'png' in content_type:
                ext = '.png'
            elif 'gif' in content_type:
                ext = '.gif'
            elif 'webp' in content_type:
                ext = '.webp'
            else:
                ext = '.jpg'  # 默认使用jpg
    else:
        ext = '.jpg'
    
    # 生成文件名：股票代码-序号.扩展名
    filename = f"{code}-{index}{ext}"
    file_path = date_dir / filename
    
    # 如果文件已存在，增加序号直到找到不存在的文件名
    counter = index
    while file_path.exists():
        counter += 1
        filename = f"{code}-{counter}{ext}"
        file_path = date_dir / filename
    
    # 保存文件（直接复制，不调整格式）
    file.save(str(file_path))
    
    # 返回相对路径（用于存储到数据库）
    # 格式：日期/股票代码-序号.扩展名
    relative_path = f"{date}/{filename}"
    
    print(f"[DEBUG] 图片保存成功: {relative_path}, 完整路径: {file_path}")
    return relative_path


def get_image_full_path(relative_path: str) -> str:
    """
    根据相对路径获取完整路径
    relative_path: 数据库存储的相对路径（如：2024-01-01/603083-1.jpg）
    返回: 完整文件路径
    """
    upload_dir = get_image_upload_dir()
    return str(Path(upload_dir) / relative_path)


def get_image_url(relative_path: str) -> str:
    """
    获取图片访问URL（用于前端显示）
    relative_path: 数据库存储的相对路径
    返回: 图片URL
    """
    # 这里可以返回静态文件URL，或者直接返回文件路径
    # 暂时返回相对路径，前端可以通过API访问
    return f"/api/images/{relative_path}"


def delete_image_file(relative_path: str) -> bool:
    """
    删除图片文件
    relative_path: 数据库存储的相对路径
    返回: 是否删除成功
    """
    try:
        full_path = get_image_full_path(relative_path)
        if os.path.exists(full_path):
            os.remove(full_path)
            print(f"[DEBUG] 图片删除成功: {relative_path}")
            return True
        return False
    except Exception as e:
        print(f"[ERROR] 删除图片失败: {relative_path}, 错误: {e}")
        return False


def delete_images(relative_paths: List[str]) -> bool:
    """
    批量删除图片文件
    relative_paths: 相对路径列表
    返回: 是否全部删除成功
    """
    success = True
    for path in relative_paths:
        if not delete_image_file(path):
            success = False
    return success


def move_images_to_new_date(relative_paths: List[str], old_date: str, new_date: str, code: str) -> List[str]:
    """
    将图片文件从旧日期文件夹移动到新日期文件夹，并更新路径
    relative_paths: 现有的相对路径列表（如：['2024-01-01/603083-1.jpg', '2024-01-01/603083-2.jpg']）
    old_date: 旧日期，格式：YYYY-MM-DD
    new_date: 新日期，格式：YYYY-MM-DD
    code: 股票代码
    返回: 更新后的相对路径列表
    """
    if old_date == new_date:
        # 日期没有改变，直接返回原路径
        return relative_paths
    
    upload_dir = get_image_upload_dir()
    new_paths = []
    
    # 创建新日期目录
    new_date_dir = Path(upload_dir) / new_date
    new_date_dir.mkdir(parents=True, exist_ok=True)
    
    for idx, old_relative_path in enumerate(relative_paths, start=1):
        try:
            # 获取旧文件的完整路径
            old_full_path = get_image_full_path(old_relative_path)
            
            if not os.path.exists(old_full_path):
                print(f"[WARNING] 图片文件不存在: {old_full_path}，跳过")
                continue
            
            # 获取原文件的扩展名
            old_path_obj = Path(old_relative_path)
            ext = old_path_obj.suffix or '.jpg'
            
            # 生成新文件名：股票代码-序号.扩展名
            new_filename = f"{code}-{idx}{ext}"
            new_file_path = new_date_dir / new_filename
            
            # 如果文件已存在，增加序号直到找到不存在的文件名
            counter = idx
            while new_file_path.exists():
                counter += 1
                new_filename = f"{code}-{counter}{ext}"
                new_file_path = new_date_dir / new_filename
            
            # 移动文件
            shutil.move(str(old_full_path), str(new_file_path))
            
            # 生成新的相对路径
            new_relative_path = f"{new_date}/{new_filename}"
            new_paths.append(new_relative_path)
            
            print(f"[DEBUG] 图片移动成功: {old_relative_path} -> {new_relative_path}")
            
        except Exception as e:
            print(f"[ERROR] 移动图片失败: {old_relative_path}, 错误: {e}")
            # 如果移动失败，保留原路径
            new_paths.append(old_relative_path)
    
    # 如果旧日期文件夹为空，尝试删除它
    old_date_dir = Path(upload_dir) / old_date
    if old_date_dir.exists():
        try:
            # 检查文件夹是否为空
            if not any(old_date_dir.iterdir()):
                old_date_dir.rmdir()
                print(f"[DEBUG] 删除空文件夹: {old_date_dir}")
        except Exception as e:
            print(f"[WARNING] 删除空文件夹失败: {old_date_dir}, 错误: {e}")
    
    return new_paths
