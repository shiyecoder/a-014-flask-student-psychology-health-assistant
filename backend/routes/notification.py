# -*- coding: utf-8 -*-
"""通知路由"""
from flask import Blueprint, request
from models import db, Notification, User
from utils.auth import login_required, admin_required
from utils.response import success, error, page_response

bp = Blueprint('notification', __name__)


@bp.route('/list', methods=['GET'])
@login_required
def my_notifications():
    """获取我的通知列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    is_read = request.args.get('isRead', type=int)

    query = Notification.query.filter_by(user_id=request.user_id)
    if is_read is not None:
        query = query.filter_by(is_read=is_read)
    query = query.order_by(Notification.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/<int:notif_id>/read', methods=['PUT'])
@login_required
def mark_read(notif_id):
    """标记已读"""
    notif = Notification.query.get(notif_id)
    if notif and notif.user_id == request.user_id:
        notif.is_read = 1
        db.session.commit()
    return success(msg='已标记已读')


@bp.route('/read-all', methods=['PUT'])
@login_required
def mark_all_read():
    """全部标记已读"""
    Notification.query.filter_by(user_id=request.user_id, is_read=0).update({'is_read': 1})
    db.session.commit()
    return success(msg='已全部标记已读')


@bp.route('/unread-count', methods=['GET'])
@login_required
def unread_count():
    """获取未读通知数量"""
    count = Notification.query.filter_by(user_id=request.user_id, is_read=0).count()
    return success({'count': count})


@bp.route('/admin/list', methods=['GET'])
@admin_required
def admin_notification_list():
    """管理员通知列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    query = Notification.query.order_by(Notification.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/send', methods=['POST'])
@admin_required
def send_notification():
    """发送系统通知（管理员）"""
    data = request.get_json()
    title = data.get('title', '')
    content = data.get('content', '')
    target = data.get('target', 'all')  # all / student / counselor / 具体user_id

    if not title:
        return error('标题不能为空')

    if target == 'all':
        users = User.query.filter_by(status=1).all()
    elif target in ('student', 'counselor'):
        users = User.query.filter_by(role=target, status=1).all()
    else:
        users = [User.query.get(int(target))] if target.isdigit() else []

    count = 0
    for user in users:
        if user:
            notif = Notification(user_id=user.id, title=title, content=content, type='system')
            db.session.add(notif)
            count += 1
    db.session.commit()
    return success({'count': count}, f'已发送给{count}个用户')
