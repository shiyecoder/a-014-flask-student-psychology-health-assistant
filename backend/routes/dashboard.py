# -*- coding: utf-8 -*-
"""学生/咨询师 Dashboard API"""
from flask import Blueprint, request as req
from models import db, User, Diary, SentimentResult, Assessment, Appointment, Scale, Notification, Alert, Schedule, emotion_label
from utils.auth import login_required
from utils.response import success
from datetime import datetime, timedelta
from sqlalchemy import func, extract

bp = Blueprint('dashboard', __name__)


@bp.route('/student', methods=['GET'])
@login_required
def student_dashboard():
    """学生首页数据看板"""
    uid = req.user_id
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    # 基础统计
    diary_count = Diary.query.filter_by(user_id=uid).count()
    assessment_count = Assessment.query.filter_by(user_id=uid).count()
    appointment_count = Appointment.query.filter_by(student_id=uid).count()
    unread_count = Notification.query.filter_by(user_id=uid, is_read=False).count()

    # 最近情绪均值（近7天）
    week_ago = now - timedelta(days=7)
    recent_diaries = Diary.query.filter(
        Diary.user_id == uid, Diary.created_at >= week_ago
    ).all()
    scores = [d.sentiment.score for d in recent_diaries if d.sentiment]
    avg_emotion = round(sum(scores) / len(scores), 2) if scores else None

    # 最近3条日记
    recent_diary_list = Diary.query.filter_by(user_id=uid).order_by(
        Diary.created_at.desc()
    ).limit(3).all()
    recent_diaries_data = [{
        'id': d.id, 'title': d.title, 'moodTag': d.mood_tag,
        'date': d.created_at.strftime('%m-%d'),
        'score': d.sentiment.score if d.sentiment else None,
        'emotionType': emotion_label(d.sentiment.emotion_type) if d.sentiment else None
    } for d in recent_diary_list]

    # 最近/即将到来的预约
    upcoming = Appointment.query.filter(
        Appointment.student_id == uid,
        Appointment.status.in_(['pending', 'confirmed']),
        Appointment.schedule_date >= today_start.strftime('%Y-%m-%d')
    ).order_by(Appointment.schedule_date.asc()).limit(3).all()
    upcoming_data = [{
        'id': a.id,
        'counselorName': User.query.get(a.counselor_id).real_name if User.query.get(a.counselor_id) else '咨询师',
        'date': a.schedule_date if isinstance(a.schedule_date, str) else a.schedule_date.strftime('%Y-%m-%d') if a.schedule_date else '',
        'time': a.schedule_time or '',
        'status': a.status,
        'reason': a.reason or ''
    } for a in upcoming]

    # 可用量表数
    available_scales = Scale.query.filter_by(status=1).count()

    # 最近一次测评
    last_assessment = Assessment.query.filter_by(user_id=uid).order_by(
        Assessment.created_at.desc()
    ).first()
    last_assessment_data = None
    if last_assessment:
        scale = Scale.query.get(last_assessment.scale_id)
        last_assessment_data = {
            'id': last_assessment.id,
            'scaleName': scale.name if scale else '',
            'score': last_assessment.total_score,
            'date': last_assessment.created_at.strftime('%Y-%m-%d'),
        }

    # 本月日记数
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_diary_count = Diary.query.filter(
        Diary.user_id == uid, Diary.created_at >= month_start
    ).count()

    # 连续写日记天数
    all_diary_dates = db.session.query(
        func.date(Diary.created_at)
    ).filter(Diary.user_id == uid).distinct().order_by(
        func.date(Diary.created_at).desc()
    ).all()
    streak = 0
    check_date = now.date()
    diary_date_set = {str(r[0]) for r in all_diary_dates}
    while str(check_date) in diary_date_set:
        streak += 1
        check_date -= timedelta(days=1)

    return success({
        'diaryCount': diary_count,
        'assessmentCount': assessment_count,
        'appointmentCount': appointment_count,
        'unreadCount': unread_count,
        'avgEmotion': avg_emotion,
        'recentDiaries': recent_diaries_data,
        'upcomingAppointments': upcoming_data,
        'availableScales': available_scales,
        'lastAssessment': last_assessment_data,
        'monthDiaryCount': month_diary_count,
        'diaryStreak': streak,
    })


@bp.route('/counselor', methods=['GET'])
@login_required
def counselor_dashboard():
    """咨询师首页数据看板"""
    uid = req.user_id
    now = datetime.now()
    today_str = now.strftime('%Y-%m-%d')
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # 基础统计
    pending_count = Appointment.query.filter_by(counselor_id=uid, status='pending').count()
    today_count = Appointment.query.filter(
        Appointment.counselor_id == uid,
        Appointment.schedule_date == today_str
    ).count()
    month_completed = Appointment.query.filter(
        Appointment.counselor_id == uid, Appointment.status == 'completed',
        Appointment.updated_at >= month_start
    ).count()
    total_students = db.session.query(
        func.count(func.distinct(Appointment.student_id))
    ).filter(Appointment.counselor_id == uid).scalar() or 0
    unread_count = Notification.query.filter_by(user_id=uid, is_read=False).count()

    # 今日预约列表
    today_appts = Appointment.query.filter(
        Appointment.counselor_id == uid,
        Appointment.schedule_date == today_str
    ).order_by(Appointment.schedule_time.asc()).all()
    today_list = []
    for a in today_appts:
        stu = User.query.get(a.student_id)
        today_list.append({
            'id': a.id,
            'studentName': stu.real_name if stu else '学生',
            'time': a.schedule_time or '',
            'reason': a.reason or '',
            'status': a.status,
        })

    # 近7天每日咨询数趋势
    week_trend = []
    for i in range(6, -1, -1):
        d = now - timedelta(days=i)
        day_str = d.strftime('%Y-%m-%d')
        count = Appointment.query.filter(
            Appointment.counselor_id == uid,
            Appointment.schedule_date == day_str
        ).count()
        week_trend.append({'date': d.strftime('%m-%d'), 'count': count})

    # 预约状态分布
    status_counts = db.session.query(
        Appointment.status, func.count(Appointment.id)
    ).filter(Appointment.counselor_id == uid).group_by(Appointment.status).all()
    status_label = {'pending': '待确认', 'confirmed': '已确认', 'completed': '已完成',
                    'cancelled': '已取消', 'rejected': '已拒绝'}
    status_data = [{'name': status_label.get(s, s), 'value': c} for s, c in status_counts]

    # 本周排班
    schedules = Schedule.query.filter_by(counselor_id=uid).order_by(Schedule.weekday.asc()).all()
    weekday_map = {1: '周一', 2: '周二', 3: '周三', 4: '周四', 5: '周五', 6: '周六', 7: '周日'}
    schedule_data = [{
        'id': s.id,
        'weekday': weekday_map.get(s.weekday, f'第{s.weekday}天'),
        'weekdayNum': s.weekday,
        'startTime': s.start_time,
        'endTime': s.end_time,
        'maxCapacity': s.max_capacity
    } for s in schedules]

    # 需关注学生（有活跃预警的学生）
    alert_students = db.session.query(Alert.student_id, User.real_name, Alert.alert_level, Alert.reason).join(
        User, Alert.student_id == User.id
    ).filter(
        Alert.status == 'active',
        Alert.student_id.in_(
            db.session.query(func.distinct(Appointment.student_id)).filter(
                Appointment.counselor_id == uid
            )
        )
    ).limit(5).all()
    alert_data = [{
        'studentId': a[0], 'studentName': a[1],
        'level': a[2], 'reason': a[3]
    } for a in alert_students]

    # 累计咨询时长（已完成预约数 * 1小时估算）
    total_completed = Appointment.query.filter_by(counselor_id=uid, status='completed').count()

    return success({
        'pendingCount': pending_count,
        'todayCount': today_count,
        'monthCompleted': month_completed,
        'totalStudents': total_students,
        'unreadCount': unread_count,
        'todayAppointments': today_list,
        'weekTrend': week_trend,
        'statusDist': status_data,
        'schedules': schedule_data,
        'alertStudents': alert_data,
        'totalCompleted': total_completed,
    })


@bp.route('/counselor/students', methods=['GET'])
@login_required
def counselor_students():
    """咨询师查看关联学生列表（曾预约过的学生）"""
    uid = req.user_id
    page = req.args.get('page', 1, type=int)
    per_page = req.args.get('perPage', 10, type=int)
    keyword = req.args.get('keyword', '')

    # 获取该咨询师服务过的学生ID
    student_ids_q = db.session.query(
        func.distinct(Appointment.student_id)
    ).filter(Appointment.counselor_id == uid)

    query = User.query.filter(User.id.in_(student_ids_q), User.role == 'student')
    if keyword:
        query = query.filter(
            db.or_(User.real_name.like(f'%{keyword}%'), User.username.like(f'%{keyword}%'))
        )
    query = query.order_by(User.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    result = []
    for u in pagination.items:
        d = u.to_dict()
        # 附加最近情绪
        latest_diary = Diary.query.filter_by(user_id=u.id).order_by(Diary.created_at.desc()).first()
        if latest_diary and latest_diary.sentiment:
            d['latestEmotion'] = {'positive': '积极', 'negative': '消极', 'neutral': '中性'}.get(
                latest_diary.sentiment.emotion_type, '中性')
        else:
            d['latestEmotion'] = None
        result.append(d)

    from utils.response import page_response
    return page_response(result, pagination.total, page, per_page)
