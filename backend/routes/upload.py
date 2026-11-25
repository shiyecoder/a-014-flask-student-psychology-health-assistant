# -*- coding: utf-8 -*-
"""文件上传路由"""
import os
import uuid
from datetime import datetime
from flask import Blueprint, request, send_from_directory, current_app
from utils.auth import login_required
from utils.response import success, error

bp = Blueprint('upload', __name__)


@bp.route('/image', methods=['POST'])
@login_required
def upload_image():
    """上传图片"""
    if 'file' not in request.files:
        return error('没有上传文件')

    file = request.files['file']
    if file.filename == '':
        return error('文件名为空')

    # 检查文件类型
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'webp'})
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in allowed:
        return error('不支持的文件类型')

    # 生成安全文件名
    filename = f'{uuid.uuid4().hex}.{ext}'
    # 按日期分目录
    date_dir = datetime.now().strftime('%Y%m%d')
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], date_dir)
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, filename)
    file.save(file_path)

    # 返回相对路径
    url = f'/api/upload/file/{date_dir}/{filename}'
    return success({'url': url}, '上传成功')


@bp.route('/resource', methods=['POST'])
@login_required
def upload_resource_file():
    """上传资源文件（支持文档、音视频等）"""
    if 'file' not in request.files:
        return error('没有上传文件')

    file = request.files['file']
    if file.filename == '':
        return error('文件名为空')

    allowed = current_app.config.get('ALLOWED_FILE_EXTENSIONS',
        {'png','jpg','jpeg','gif','webp','pdf','doc','docx','ppt','pptx','xls','xlsx','mp3','mp4','avi','mov','zip','rar','txt'})
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in allowed:
        return error('不支持的文件类型')

    filename = f'{uuid.uuid4().hex}.{ext}'
    date_dir = datetime.now().strftime('%Y%m%d')
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'resources', date_dir)
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, filename)
    file.save(file_path)

    url = f'/api/upload/file/resources/{date_dir}/{filename}'
    # 保留原始文件名
    original_name = file.filename
    return success({'url': url, 'fileName': original_name}, '上传成功')


@bp.route('/file/<path:filepath>', methods=['GET'])
def serve_file(filepath):
    """提供静态文件访问"""
    upload_folder = current_app.config['UPLOAD_FOLDER']
    directory = os.path.dirname(os.path.join(upload_folder, filepath))
    filename = os.path.basename(filepath)
    return send_from_directory(directory, filename)
