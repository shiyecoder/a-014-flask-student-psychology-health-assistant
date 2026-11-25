# -*- coding: utf-8 -*-
"""日记相关路由 - 心情树洞CRUD + 情感分析"""
from flask import Blueprint, request
from models import db, Diary, SentimentResult, DiaryLike, DiaryComment, Alert, AlertConfig, Notification, emotion_label
from utils.auth import login_required
from utils.response import success, error, page_response
from utils.sentiment import analyze_sentiment
import json

bp = Blueprint('diary', __name__)


@bp.route('/list', methods=['GET'])
@login_required
def my_diaries():
    """获取我的日记列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    mood_tag = request.args.get('moodTag', '')
    keyword = request.args.get('keyword', '')

    query = Diary.query.filter_by(user_id=request.user_id)
    if mood_tag:
        query = query.filter_by(mood_tag=mood_tag)
    if keyword:
        query = query.filter(Diary.content.like(f'%{keyword}%'))
    query = query.order_by(Diary.created_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/create', methods=['POST'])
@bp.route('/', methods=['POST'], strict_slashes=False)
@login_required
def create_diary():
    """发布日记"""
    data = request.get_json()
    content = data.get('content', '').strip()
    if not content:
        return error('日记内容不能为空')

    # 兼容前端 isPublic 字段
    privacy = data.get('privacy', 'private')
    if 'isPublic' in data:
        privacy = 'public' if data['isPublic'] else 'private'

    diary = Diary(
        user_id=request.user_id,
        title=data.get('title', ''),
        content=content,
        images=json.dumps(data.get('images', [])),
        mood_tag=data.get('moodTag', ''),
        privacy=privacy
    )
    db.session.add(diary)
    db.session.flush()

    # 自动进行情感分析
    score, emotion_type, keywords = analyze_sentiment(content)
    sr = SentimentResult(
        diary_id=diary.id, score=score,
        emotion_type=emotion_type, keywords=keywords
    )
    db.session.add(sr)
    db.session.commit()

    # 自动预警检测：检查近N天情绪连续偏低
    _check_sentiment_alert(request.user_id, score)

    return success(diary.to_dict(), '发布成功')


def _check_sentiment_alert(user_id, current_score):
    """检查是否需要触发情绪预警"""
    from datetime import datetime, timedelta
    try:
        # 获取预警配置
        threshold_cfg = AlertConfig.query.filter_by(config_key='emotion_threshold').first()
        days_cfg = AlertConfig.query.filter_by(config_key='emotion_days').first()
        threshold = float(threshold_cfg.config_value) if threshold_cfg else 0.3
        days = int(days_cfg.config_value) if days_cfg else 3
        # 检查近N天的情绪分值
        start = datetime.now() - timedelta(days=days)
        recent_scores = db.session.query(SentimentResult.score).join(Diary).filter(
            Diary.user_id == user_id,
            SentimentResult.analyzed_at >= start
        ).all()
        if len(recent_scores) >= days:
            avg_score = sum(s[0] for s in recent_scores) / len(recent_scores)
            if avg_score < threshold:
                # 检查是否已有未处理的同类预警
                existing = Alert.query.filter_by(
                    student_id=user_id, alert_type='emotion', status='active'
                ).first()
                if not existing:
                    alert = Alert(
                        student_id=user_id, alert_type='emotion',
                        alert_level='urgent' if avg_score < 0.15 else ('important' if avg_score < 0.25 else 'normal'),
                        reason=f'近{days}天情绪评分均值{avg_score:.2f}，低于阈值{threshold}',
                        status='active'
                    )
                    db.session.add(alert)
                    # 发送温馨提示通知给学生
                    notif = Notification(
                        user_id=user_id, title='温馨提示',
                        content='最近你的情绪波动较大，记得多关注自己的心理状态哦！如有需要可预约心理咨询。',
                        type='system'
                    )
                    db.session.add(notif)
                    db.session.commit()
    except Exception:
        pass  # 预警检测不影响正常日记发布


@bp.route('/<int:diary_id>', methods=['GET'])
@login_required
def get_diary(diary_id):
    """获取日记详情"""
    diary = Diary.query.get(diary_id)
    if not diary:
        return error('日记不存在', 404)
    if diary.privacy == 'private' and diary.user_id != request.user_id:
        return error('无权查看', 403)
    # 检查当前用户是否已点赞
    liked = DiaryLike.query.filter_by(diary_id=diary_id, user_id=request.user_id).first()
    data = diary.to_dict()
    data['liked'] = bool(liked)
    return success(data)


@bp.route('/<int:diary_id>', methods=['PUT'])
@login_required
def update_diary(diary_id):
    """编辑日记"""
    diary = Diary.query.get(diary_id)
    if not diary or diary.user_id != request.user_id:
        return error('无权操作')
    data = request.get_json()
    diary.title = data.get('title', diary.title)
    diary.content = data.get('content', diary.content)
    diary.images = json.dumps(data.get('images', []))
    diary.mood_tag = data.get('moodTag', diary.mood_tag)
    # 兼容前端 isPublic 字段
    if 'isPublic' in data:
        diary.privacy = 'public' if data['isPublic'] else 'private'
    else:
        diary.privacy = data.get('privacy', diary.privacy)

    # 重新进行情感分析
    if diary.content:
        score, emotion_type, keywords = analyze_sentiment(diary.content)
        if diary.sentiment:
            diary.sentiment.score = score
            diary.sentiment.emotion_type = emotion_type
            diary.sentiment.keywords = keywords
        else:
            sr = SentimentResult(diary_id=diary.id, score=score, emotion_type=emotion_type, keywords=keywords)
            db.session.add(sr)

    db.session.commit()
    return success(diary.to_dict(), '更新成功')


@bp.route('/<int:diary_id>', methods=['DELETE'])
@login_required
def delete_diary(diary_id):
    """删除日记"""
    diary = Diary.query.get(diary_id)
    if not diary or diary.user_id != request.user_id:
        return error('无权操作')
    db.session.delete(diary)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/square', methods=['GET'])
@login_required
def diary_square():
    """公开日记广场（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    query = Diary.query.filter_by(privacy='public').order_by(Diary.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    items = []
    for diary in pagination.items:
        data = diary.to_dict()
        data['liked'] = bool(DiaryLike.query.filter_by(diary_id=diary.id, user_id=request.user_id).first())
        data['isLiked'] = data['liked']
        data['commentCount'] = DiaryComment.query.filter_by(diary_id=diary.id).count()
        items.append(data)
    return success({
        'list': items, 'total': pagination.total,
        'page': page, 'perPage': per_page
    })


@bp.route('/<int:diary_id>/like', methods=['POST', 'DELETE'])
@login_required
def toggle_like(diary_id):
    """点赞/取消点赞"""
    diary = Diary.query.get(diary_id)
    if not diary:
        return error('日记不存在')
    existing = DiaryLike.query.filter_by(diary_id=diary_id, user_id=request.user_id).first()
    if existing:
        db.session.delete(existing)
        diary.likes = max(0, diary.likes - 1)
        msg = '取消点赞'
    else:
        like = DiaryLike(diary_id=diary_id, user_id=request.user_id)
        db.session.add(like)
        diary.likes += 1
        msg = '点赞成功'
    db.session.commit()
    return success({'likes': diary.likes, 'liked': not bool(existing)}, msg)


@bp.route('/<int:diary_id>/comments', methods=['GET'])
@login_required
def get_comments(diary_id):
    """获取日记评论"""
    comments = DiaryComment.query.filter_by(diary_id=diary_id).order_by(DiaryComment.created_at.asc()).all()
    return success([c.to_dict() for c in comments])


@bp.route('/<int:diary_id>/comment', methods=['POST'])
@login_required
def add_comment(diary_id):
    """发表评论"""
    data = request.get_json()
    content = data.get('content', '').strip()
    if not content:
        return error('评论内容不能为空')
    comment = DiaryComment(diary_id=diary_id, user_id=request.user_id, content=content)
    db.session.add(comment)
    db.session.commit()
    return success(comment.to_dict(), '评论成功')


@bp.route('/emotion/data', methods=['GET'])
@bp.route('/emotion-data', methods=['GET'])
@login_required
def emotion_data():
    """获取情绪数据（用于可视化图表）"""
    days = request.args.get('days', 30, type=int)
    from datetime import datetime, timedelta
    start_date = datetime.now() - timedelta(days=days)

    diaries = Diary.query.filter(
        Diary.user_id == request.user_id,
        Diary.created_at >= start_date
    ).order_by(Diary.created_at.asc()).all()

    data = []
    for d in diaries:
        if d.sentiment:
            data.append({
                'date': d.created_at.strftime('%Y-%m-%d'),
                'score': d.sentiment.score,
                'emotionType': emotion_label(d.sentiment.emotion_type),
                'moodTag': d.mood_tag
            })
    return success(data)


@bp.route('/emotion/calendar', methods=['GET'])
@bp.route('/emotion-calendar', methods=['GET'])
@login_required
def emotion_calendar():
    """获取情绪日历数据"""
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    from datetime import datetime
    if not year or not month:
        now = datetime.now()
        year, month = now.year, now.month

    from sqlalchemy import extract
    diaries = Diary.query.filter(
        Diary.user_id == request.user_id,
        extract('year', Diary.created_at) == year,
        extract('month', Diary.created_at) == month
    ).all()

    calendar_data = {}
    for d in diaries:
        day = d.created_at.strftime('%Y-%m-%d')
        if d.sentiment:
            if day not in calendar_data:
                calendar_data[day] = {'scores': [], 'types': []}
            calendar_data[day]['scores'].append(d.sentiment.score)
            calendar_data[day]['types'].append(d.sentiment.emotion_type)

    # 计算每天平均值
    result = []
    for day, info in calendar_data.items():
        avg_score = sum(info['scores']) / len(info['scores'])
        emotion = 'positive' if avg_score > 0.6 else ('negative' if avg_score < 0.4 else 'neutral')
        result.append({'date': day, 'score': round(avg_score, 4), 'emotionType': emotion})

    return success(result)


@bp.route('/emotion/report', methods=['GET'])
@bp.route('/emotion-report', methods=['GET'])
@login_required
def emotion_report():
    """获取情绪报告"""
    from datetime import datetime, timedelta
    now = datetime.now()
    # 近30天数据
    start = now - timedelta(days=30)
    diaries = Diary.query.filter(
        Diary.user_id == request.user_id,
        Diary.created_at >= start
    ).all()

    if not diaries:
        return success({'avgScore': 0.5, 'diaryCount': 0, 'distribution': {}, 'keywords': [], 'bestDay': '-', 'worstDay': '-'})

    scores = [d.sentiment.score for d in diaries if d.sentiment]
    avg_score = round(sum(scores) / len(scores), 4) if scores else 0.5
    distribution = {'positive': 0, 'neutral': 0, 'negative': 0}
    all_keywords = []
    scored_days = []
    for d in diaries:
        if d.sentiment:
            distribution[d.sentiment.emotion_type] = distribution.get(d.sentiment.emotion_type, 0) + 1
            scored_days.append({'date': d.created_at.strftime('%Y-%m-%d'), 'score': d.sentiment.score})
            if d.sentiment.keywords:
                all_keywords.extend(d.sentiment.keywords.split(','))

    # 统计高频关键词
    from collections import Counter
    keyword_counts = Counter(all_keywords).most_common(10)
    best_day = max(scored_days, key=lambda item: item['score'])['date'] if scored_days else '-'
    worst_day = min(scored_days, key=lambda item: item['score'])['date'] if scored_days else '-'

    return success({
        'avgScore': avg_score, 'diaryCount': len(diaries),
        'distribution': distribution,
        'bestDay': best_day,
        'worstDay': worst_day,
        'keywords': [{'word': k, 'count': c} for k, c in keyword_counts],
        'trend': [{'date': d.created_at.strftime('%Y-%m-%d'), 'score': d.sentiment.score}
                  for d in diaries if d.sentiment]
    })
