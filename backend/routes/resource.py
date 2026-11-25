# -*- coding: utf-8 -*-
"""推荐资源路由"""
import os
from flask import Blueprint, request, current_app, send_from_directory
from models import db, Resource, SentimentResult, Diary, RecommendationLog
from utils.auth import login_required, admin_required
from utils.response import success, error, page_response

bp = Blueprint('resource', __name__)


@bp.route('/list', methods=['GET'])
@login_required
def resource_list():
    """资源列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    res_type = request.args.get('type', '')
    category = request.args.get('category', '')
    keyword = request.args.get('keyword', '')

    query = Resource.query
    if res_type:
        query = query.filter_by(type=res_type)
    if category:
        query = query.filter_by(category=category)
    if keyword:
        query = query.filter(Resource.title.like(f'%{keyword}%'))
    if request.user_role != 'admin':
        query = query.filter_by(status=1)
    query = query.order_by(Resource.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/create', methods=['POST'])
@bp.route('/', methods=['POST'], strict_slashes=False)
@admin_required
def create_resource():
    """创建资源（管理员）"""
    data = request.get_json()
    resource = Resource(
        title=data.get('title', ''),
        type=data.get('type', 'article'),
        content=data.get('content', ''),
        file_url=data.get('fileUrl', ''),
        file_name=data.get('fileName', ''),
        cover_image=data.get('coverImage', ''),
        category=data.get('category', ''),
        tags=data.get('tags', ''),
        status=data.get('status', 1)
    )
    db.session.add(resource)
    db.session.commit()
    return success(resource.to_dict(), '创建成功')


@bp.route('/<int:resource_id>', methods=['GET'])
@login_required
def get_resource(resource_id):
    """获取资源详情"""
    resource = Resource.query.get(resource_id)
    if not resource:
        return error('资源不存在', 404)
    return success(resource.to_dict())


@bp.route('/<int:resource_id>/download', methods=['GET'])
@login_required
def download_resource(resource_id):
    """下载资源附件"""
    resource = Resource.query.get(resource_id)
    if not resource:
        return error('资源不存在', 404)
    if not resource.file_url:
        return error('该资源没有可下载的附件', 404)

    relative_path = resource.file_url.replace('/api/upload/file/', '', 1).lstrip('/')
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], relative_path.replace('/', os.sep))
    if not os.path.exists(file_path):
        return error('附件不存在或已被删除', 404)

    directory = os.path.dirname(file_path)
    filename = os.path.basename(file_path)
    download_name = resource.file_name or filename
    return send_from_directory(directory, filename, as_attachment=True, download_name=download_name)


@bp.route('/<int:resource_id>', methods=['PUT'])
@admin_required
def update_resource(resource_id):
    """更新资源（管理员）"""
    resource = Resource.query.get(resource_id)
    if not resource:
        return error('资源不存在', 404)
    data = request.get_json()
    resource.title = data.get('title', resource.title)
    resource.type = data.get('type', resource.type)
    resource.content = data.get('content', resource.content)
    resource.file_url = data.get('fileUrl', resource.file_url)
    resource.file_name = data.get('fileName', resource.file_name)
    resource.cover_image = data.get('coverImage', resource.cover_image)
    resource.category = data.get('category', resource.category)
    resource.tags = data.get('tags', resource.tags)
    resource.status = data.get('status', resource.status)
    db.session.commit()
    return success(resource.to_dict(), '更新成功')


@bp.route('/<int:resource_id>', methods=['DELETE'])
@admin_required
def delete_resource(resource_id):
    """删除资源（管理员）"""
    resource = Resource.query.get(resource_id)
    if not resource:
        return error('资源不存在', 404)
    db.session.delete(resource)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/recommend', methods=['GET'])
@login_required
def recommend():
    """智能推荐资源（根据用户情绪）"""
    # 获取用户近期情绪
    from datetime import timedelta, datetime
    recent_diaries = Diary.query.filter(
        Diary.user_id == request.user_id,
        Diary.created_at >= datetime.now() - timedelta(days=7)
    ).all()

    scores = [d.sentiment.score for d in recent_diaries if d.sentiment]
    avg_score = sum(scores) / len(scores) if scores else 0.5

    # 根据情绪推荐不同类型的资源
    query = Resource.query.filter_by(status=1)
    if avg_score < 0.4:
        # 消极情绪 -> 推荐治愈系和舒缓内容
        query = query.filter(Resource.category.in_(['治愈', '舒缓', '放松']))
    elif avg_score > 0.6:
        # 积极情绪 -> 推荐成长和知识类
        query = query.filter(Resource.category.in_(['成长', '知识', '心理科普']))

    resources = query.order_by(db.func.rand()).limit(6).all()
    # 如果推荐数量不足，补充随机资源
    if len(resources) < 6:
        existing_ids = [r.id for r in resources]
        more = Resource.query.filter(
            Resource.status == 1,
            ~Resource.id.in_(existing_ids) if existing_ids else True
        ).order_by(db.func.rand()).limit(6 - len(resources)).all()
        resources.extend(more)

    # 记录推荐日志
    for r in resources:
        db.session.add(RecommendationLog(
            user_id=request.user_id, resource_id=r.id, emotion_score=avg_score
        ))
    db.session.commit()

    return success({
        'resources': [r.to_dict() for r in resources],
        'avgScore': avg_score,
        'needIntervention': avg_score < 0.3
    })


@bp.route('/recommend/log', methods=['GET'])
@login_required
def recommend_log():
    """获取推荐记录"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    query = RecommendationLog.query
    if request.user_role != 'admin':
        query = query.filter_by(user_id=request.user_id)
    query = query.order_by(RecommendationLog.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)
