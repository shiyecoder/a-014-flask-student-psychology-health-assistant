# -*- coding: utf-8 -*-
"""JWT认证工具"""
import jwt
import functools
from datetime import datetime, timedelta
from flask import request, jsonify, current_app


def generate_token(user_id, role):
    """生成JWT Token"""
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(seconds=current_app.config['JWT_EXPIRATION']),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')


def parse_token(token):
    """解析JWT Token"""
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def login_required(f):
    """登录验证装饰器"""
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '')
        if token.startswith('Bearer '):
            token = token[7:]
        # 支持query参数传递token（用于文件下载等场景）
        if not token:
            token = request.args.get('token', '')
        if not token:
            return jsonify({'code': 401, 'msg': '未登录'}), 401
        payload = parse_token(token)
        if not payload:
            return jsonify({'code': 401, 'msg': '登录已过期'}), 401
        request.user_id = payload['user_id']
        request.user_role = payload['role']
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """管理员权限装饰器"""
    @functools.wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if request.user_role != 'admin':
            return jsonify({'code': 403, 'msg': '无权限'}), 403
        return f(*args, **kwargs)
    return decorated


def counselor_required(f):
    """咨询师权限装饰器"""
    @functools.wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if request.user_role not in ('counselor', 'admin'):
            return jsonify({'code': 403, 'msg': '无权限'}), 403
        return f(*args, **kwargs)
    return decorated
