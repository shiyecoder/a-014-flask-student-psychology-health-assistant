# -*- coding: utf-8 -*-
"""统一响应格式"""
from flask import jsonify


def success(data=None, msg='操作成功'):
    """成功响应"""
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def error(msg='操作失败', code=400):
    """失败响应"""
    return jsonify({'code': code, 'msg': msg})


def page_response(items, total, page, per_page):
    """分页响应"""
    return jsonify({
        'code': 200, 'msg': '操作成功',
        'data': {
            'list': [item.to_dict() if hasattr(item, 'to_dict') else item for item in items],
            'total': total, 'page': page, 'perPage': per_page
        }
    })
