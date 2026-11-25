# -*- coding: utf-8 -*-
"""管理员路由 - 数据看板、学生管理、预警"""
from flask import Blueprint, request
from models import db, User, StudentProfile, CounselorProfile, Diary, SentimentResult, Assessment, Appointment, Alert, AlertConfig, Notification, Resource, emotion_label
from utils.auth import admin_required, login_required
from utils.response import success, error, page_response
from datetime import datetime, timedelta
from sqlalchemy import func, extract

bp = Blueprint('admin', __name__)


@bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    """管理员数据看板"""
    now = datetime.now()
    this_month_start = now.replace(day=1, hour=0, minute=0, second=0)
    last_month_start = (this_month_start - timedelta(days=1)).replace(day=1)
    week_start = now - timedelta(days=now.weekday())

    # 基础统计
    total_students = User.query.filter_by(role='student').count()
    total_counselors = User.query.filter_by(role='counselor').count()
    total_diaries = Diary.query.count()
    total_assessments = Assessment.query.count()
    total_appointments = Appointment.query.count()
    active_alerts = Alert.query.filter_by(status='active').count()

    # 本月新增学生
    new_students_month = User.query.filter(
        User.role == 'student', User.created_at >= this_month_start).count()

    # 近7天每日注册趋势
    reg_trend = []
    for i in range(6, -1, -1):
        d = now - timedelta(days=i)
        day_start = d.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = d.replace(hour=23, minute=59, second=59)
        count = User.query.filter(User.created_at.between(day_start, day_end), User.role == 'student').count()
        reg_trend.append({'date': d.strftime('%m-%d'), 'count': count})

    # 情绪分布统计
    emotion_dist = db.session.query(
        SentimentResult.emotion_type, func.count(SentimentResult.id)
    ).group_by(SentimentResult.emotion_type).all()
    emotion_data = {t: c for t, c in emotion_dist}

    # 近7天日记发布趋势
    diary_trend = []
    for i in range(6, -1, -1):
        d = now - timedelta(days=i)
        day_start = d.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = d.replace(hour=23, minute=59, second=59)
        count = Diary.query.filter(Diary.created_at.between(day_start, day_end)).count()
        diary_trend.append({'date': d.strftime('%m-%d'), 'count': count})

    # 近6个月测评完成数
    assess_monthly = []
    for i in range(5, -1, -1):
        m = now.month - i
        y = now.year
        if m <= 0:
            m += 12
            y -= 1
        count = Assessment.query.filter(
            extract('year', Assessment.created_at) == y,
            extract('month', Assessment.created_at) == m
        ).count()
        assess_monthly.append({'month': f'{y}-{m:02d}', 'count': count})

    # 预约状态分布
    appt_status = db.session.query(
        Appointment.status, func.count(Appointment.id)
    ).group_by(Appointment.status).all()
    appt_status_data = {s: c for s, c in appt_status}

    # 预警等级分布
    alert_level = db.session.query(
        Alert.alert_level, func.count(Alert.id)
    ).filter(Alert.status == 'active').group_by(Alert.alert_level).all()
    alert_level_data = {l: c for l, c in alert_level}

    # 各学院学生数统计
    college_stats = db.session.query(
        StudentProfile.college, func.count(StudentProfile.id)
    ).group_by(StudentProfile.college).all()
    college_data = [{'name': c or '未填写', 'count': n} for c, n in college_stats if c]

    # 今日日记数
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_diary_count = Diary.query.filter(Diary.created_at >= today_start).count()
    pending_alert_count = Alert.query.filter_by(status='active').count()

    # 格式化emotion_dist为数组
    emotion_dist_list = [{'name': emotion_label(name) or name, 'count': cnt} for name, cnt in emotion_data.items()]
    # 格式化预约状态为数组
    status_label = {'pending': '待确认', 'confirmed': '已确认', 'completed': '已完成', 'cancelled': '已取消', 'rejected': '已拒绝'}
    appt_list = [{'name': status_label.get(s, s), 'count': c} for s, c in appt_status_data.items()]
    # 格式化预警等级为数组
    level_label = {'normal': '低', 'important': '中', 'urgent': '高'}
    alert_list = [{'name': level_label.get(l, l), 'count': c} for l, c in alert_level_data.items()]

    return success({
        'studentCount': total_students, 'counselorCount': total_counselors,
        'todayDiaryCount': today_diary_count, 'pendingAlertCount': pending_alert_count,
        'totalDiaries': total_diaries, 'totalAssessments': total_assessments,
        'totalAppointments': total_appointments,
        'registerTrend': reg_trend, 'emotionDist': emotion_dist_list,
        'diaryTrend': diary_trend, 'assessmentMonthly': assess_monthly,
        'appointmentStats': appt_list, 'alertStats': alert_list,
        'collegeStats': college_data,
    })


@bp.route('/students', methods=['GET'])
@admin_required
def student_list():
    """学生列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    keyword = request.args.get('keyword', '')
    college = request.args.get('college', '')

    query = User.query.filter_by(role='student')
    if keyword:
        query = query.filter(
            db.or_(User.real_name.like(f'%{keyword}%'), User.username.like(f'%{keyword}%'))
        )
    if college:
        query = query.join(StudentProfile).filter(StudentProfile.college.like(f'%{college}%'))
    query = query.order_by(User.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/student/<int:user_id>', methods=['PUT'])
@admin_required
def update_student(user_id):
    """编辑学生信息"""
    user = User.query.get(user_id)
    if not user:
        return error('学生不存在')
    data = request.get_json()
    user.real_name = data.get('realName', user.real_name)
    user.phone = data.get('phone', user.phone)
    user.email = data.get('email', user.email)
    if user.student_profile:
        sp = user.student_profile
        sp.college = data.get('college', sp.college)
        sp.class_name = data.get('className', sp.class_name)
        sp.grade = data.get('grade', sp.grade)
        sp.gender = data.get('gender', sp.gender)
    db.session.commit()
    return success(user.to_dict(), '更新成功')


@bp.route('/student/<int:user_id>/status', methods=['PUT'])
@admin_required
def toggle_student_status(user_id):
    """切换学生状态"""
    user = User.query.get(user_id)
    if not user:
        return error('学生不存在')
    data = request.get_json()
    user.status = data.get('status', 1 if user.status == 0 else 0)
    db.session.commit()
    return success(msg='操作成功')


@bp.route('/student/<int:user_id>/assessments', methods=['GET'])
@login_required
def student_assessments(user_id):
    """获取学生测评记录"""
    assessments = Assessment.query.filter_by(user_id=user_id).order_by(Assessment.created_at.desc()).all()
    return success([a.to_dict() for a in assessments])


@bp.route('/student/<int:user_id>/emotions', methods=['GET'])
@login_required
def student_emotions(user_id):
    """获取学生情绪数据"""
    diaries = Diary.query.filter_by(user_id=user_id).order_by(Diary.created_at.desc()).limit(30).all()
    emotion_data = []
    for d in diaries:
        if d.sentiment:
            emotion_data.append({'date': d.created_at.strftime('%Y-%m-%d'), 'score': d.sentiment.score})
    return success(emotion_data)


@bp.route('/counselor/<int:user_id>/status', methods=['PUT'])
@admin_required
def toggle_counselor_status(user_id):
    """切换咨询师状态"""
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')
    data = request.get_json()
    user.status = data.get('status', 1 if user.status == 0 else 0)
    db.session.commit()
    return success(msg='操作成功')


@bp.route('/student/<int:user_id>/profile', methods=['GET'])
@login_required
def student_profile(user_id):
    """获取学生详细档案"""
    user = User.query.get(user_id)
    if not user:
        return error('学生不存在', 404)
    data = user.to_dict()

    # 最近测评
    assessments = Assessment.query.filter_by(user_id=user_id).order_by(Assessment.created_at.desc()).limit(5).all()
    data['recentAssessments'] = [a.to_dict() for a in assessments]

    # 最近情绪数据
    diaries = Diary.query.filter_by(user_id=user_id).order_by(Diary.created_at.desc()).limit(30).all()
    emotion_data = []
    for d in diaries:
        if d.sentiment:
            emotion_data.append({'date': d.created_at.strftime('%Y-%m-%d'), 'score': d.sentiment.score})
    data['emotionData'] = emotion_data

    # 预警记录
    alerts = Alert.query.filter_by(student_id=user_id).order_by(Alert.created_at.desc()).limit(5).all()
    data['alerts'] = [a.to_dict() for a in alerts]

    return success(data)


@bp.route('/alerts', methods=['GET'])
@admin_required
def alert_list():
    """预警列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    status = request.args.get('status', '')
    level = request.args.get('level', '')
    status_map = {'pending': 'active', 'handled': 'resolved', 'ignored': 'dismissed'}
    level_map = {'低': 'normal', '中': 'important', '高': 'urgent'}

    query = Alert.query
    if status:
        query = query.filter_by(status=status_map.get(status, status))
    if level:
        query = query.filter_by(alert_level=level_map.get(level, level))
    query = query.order_by(Alert.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/alert/<int:alert_id>/handle', methods=['PUT'])
@bp.route('/alert/<int:alert_id>', methods=['PUT'])
@admin_required
def handle_alert(alert_id):
    """处理预警"""
    alert = Alert.query.get(alert_id)
    if not alert:
        return error('预警不存在')
    data = request.get_json()
    requested_status = data.get('status', 'handled')
    status_map = {'pending': 'active', 'handled': 'resolved', 'ignored': 'dismissed'}
    alert.status = status_map.get(requested_status, requested_status)
    alert.handled_by = request.user_id
    alert.handle_note = data.get('handleNote', '')
    db.session.commit()
    return success(alert.to_dict(), '处理成功')


@bp.route('/alert/create', methods=['POST'])
@bp.route('/alert', methods=['POST'])
@admin_required
def create_alert():
    """管理员手动创建预警（标记重点关注）"""
    data = request.get_json()
    student_id = data.get('studentId')
    if not student_id:
        return error('请选择学生')
    student = User.query.get(student_id)
    if not student or student.role != 'student':
        return error('学生不存在')
    level_map = {'低': 'normal', '中': 'important', '高': 'urgent'}
    alert = Alert(
        student_id=student_id,
        alert_type=data.get('alertType', 'manual'),
        alert_level=level_map.get(data.get('level', '中'), data.get('level', 'important')),
        reason=data.get('reason', '管理员手动标记重点关注'),
        status='active'
    )
    db.session.add(alert)
    db.session.commit()
    return success(alert.to_dict(), '标记成功')


@bp.route('/alert-config', methods=['GET'])
@admin_required
def get_alert_config():
    """获取预警配置"""
    configs = AlertConfig.query.all()
    return success([c.to_dict() for c in configs])


@bp.route('/alert-config', methods=['PUT'])
@bp.route('/alert-config/<int:config_id>', methods=['PUT'])
@admin_required
def update_alert_config(config_id=None):
    """更新预警配置"""
    data = request.get_json()
    if config_id:
        config = AlertConfig.query.get(config_id)
        if not config:
            return error('配置不存在')
        config.name = data.get('name', config.name)
        config.config_key = data.get('conditionType', data.get('configKey', config.config_key))
        config.config_value = str(data.get('threshold', data.get('configValue', config.config_value)))
        config.description = data.get('conditionDesc', data.get('description', config.description))
        config.level = data.get('level', config.level)
        if 'enabled' in data:
            config.enabled = data['enabled']
        db.session.commit()
        return success(config.to_dict(), '更新成功')
    configs = data.get('configs', [])
    for c in configs:
        config = AlertConfig.query.filter_by(config_key=c.get('configKey', c.get('conditionType', ''))).first()
        if config:
            config.config_value = str(c.get('configValue', c.get('threshold', config.config_value)))
        else:
            new_config = AlertConfig(
                config_key=c.get('configKey', c.get('conditionType', '')),
                config_value=str(c.get('configValue', c.get('threshold', ''))),
                description=c.get('description', c.get('conditionDesc', ''))
            )
            db.session.add(new_config)
    db.session.commit()
    return success(msg='配置更新成功')


@bp.route('/alert-config', methods=['POST'])
@admin_required
def create_alert_config():
    """创建预警配置"""
    data = request.get_json()
    config = AlertConfig(
        name=data.get('name', ''),
        config_key=data.get('conditionType', data.get('configKey', data.get('name', ''))),
        config_value=str(data.get('threshold', data.get('configValue', ''))),
        description=data.get('conditionDesc', data.get('description', '')),
        level=data.get('level', '中'),
        enabled=data.get('enabled', 1)
    )
    db.session.add(config)
    db.session.commit()
    return success(config.to_dict(), '创建成功')


@bp.route('/alert-config/<int:config_id>', methods=['DELETE'])
@admin_required
def delete_alert_config(config_id):
    """删除预警配置"""
    config = AlertConfig.query.get(config_id)
    if not config:
        return error('配置不存在')
    db.session.delete(config)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/counselors', methods=['GET'])
@admin_required
def counselor_list():
    """咨询师列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    keyword = request.args.get('keyword', '')

    query = User.query.filter_by(role='counselor')
    if keyword:
        query = query.filter(db.or_(User.real_name.like(f'%{keyword}%'), User.username.like(f'%{keyword}%')))
    query = query.order_by(User.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/counselor/create', methods=['POST'])
@bp.route('/counselor', methods=['POST'])
@admin_required
def create_counselor():
    """创建咨询师"""
    from werkzeug.security import generate_password_hash
    data = request.get_json()
    username = data.get('username', '').strip()
    if not username:
        return error('用户名不能为空')
    if User.query.filter_by(username=username).first():
        return error('用户名已存在')
    user = User(
        username=username,
        password_hash=generate_password_hash(data.get('password', '123456')),
        real_name=data.get('realName', ''),
        phone=data.get('phone', ''),
        email=data.get('email', ''),
        role='counselor'
    )
    db.session.add(user)
    db.session.flush()
    cp = CounselorProfile(
        user_id=user.id,
        staff_no=data.get('staffNo', ''),
        specialty=data.get('specialty', ''),
        title=data.get('title', ''),
        bio=data.get('bio', '')
    )
    db.session.add(cp)
    db.session.commit()
    return success(user.to_dict(), '创建成功')


@bp.route('/counselor/<int:user_id>', methods=['PUT'])
@admin_required
def update_counselor(user_id):
    """更新咨询师信息"""
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')
    data = request.get_json()
    user.real_name = data.get('realName', user.real_name)
    user.phone = data.get('phone', user.phone)
    user.email = data.get('email', user.email)
    user.status = data.get('status', user.status)
    if user.counselor_profile:
        cp = user.counselor_profile
        cp.staff_no = data.get('staffNo', cp.staff_no)
        cp.specialty = data.get('specialty', cp.specialty)
        cp.title = data.get('title', cp.title)
        cp.bio = data.get('bio', cp.bio)
    db.session.commit()
    return success(user.to_dict(), '更新成功')


@bp.route('/counselor/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_counselor(user_id):
    """删除咨询师"""
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')
    db.session.delete(user)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/statistics', methods=['GET'])
@admin_required
def statistics():
    """数据统计报表"""
    # 按学院统计
    college_stats = db.session.query(
        StudentProfile.college, func.count(StudentProfile.id)
    ).group_by(StudentProfile.college).all()

    # 按性别统计
    gender_stats = db.session.query(
        StudentProfile.gender, func.count(StudentProfile.id)
    ).group_by(StudentProfile.gender).all()

    # 按年级统计
    grade_stats = db.session.query(
        StudentProfile.grade, func.count(StudentProfile.id)
    ).group_by(StudentProfile.grade).all()

    # 情绪类型月度趋势
    now = datetime.now()
    monthly_emotion = []
    for i in range(5, -1, -1):
        m = now.month - i
        y = now.year
        if m <= 0:
            m += 12
            y -= 1
        emotions = db.session.query(
            SentimentResult.emotion_type, func.count(SentimentResult.id)
        ).filter(
            extract('year', SentimentResult.analyzed_at) == y,
            extract('month', SentimentResult.analyzed_at) == m
        ).group_by(SentimentResult.emotion_type).all()
        monthly_emotion.append({
            'month': f'{y}-{m:02d}',
            'data': {emotion_label(t) or t: c for t, c in emotions}
        })

    return success({
        'collegeStats': [{'name': c or '未填写', 'value': n} for c, n in college_stats],
        'genderStats': [{'name': g or '未填写', 'value': n} for g, n in gender_stats],
        'gradeStats': [{'name': g or '未填写', 'value': n} for g, n in grade_stats],
        'monthlyEmotion': monthly_emotion,
        # DataReport.vue需要的字段
        'emotionTrend': _get_emotion_trend(),
        'assessmentLevels': _get_assessment_levels(),
        'consultMonthly': _get_consult_monthly(),
        'resourceStats': _get_resource_stats(),
    })


def _get_emotion_trend():
    """获取近30天情绪趋势（无数据的日期用null占位，保证折线图X轴完整）"""
    now = datetime.now()
    result = []
    for i in range(29, -1, -1):
        d = now - timedelta(days=i)
        day_start = d.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = d.replace(hour=23, minute=59, second=59)
        scores = db.session.query(func.avg(SentimentResult.score), func.min(SentimentResult.score)).filter(
            SentimentResult.analyzed_at.between(day_start, day_end)).first()
        if scores[0] is not None:
            result.append({'date': d.strftime('%m-%d'), 'avgScore': round(float(scores[0]), 3), 'minScore': round(float(scores[1]), 3)})
        else:
            result.append({'date': d.strftime('%m-%d'), 'avgScore': None, 'minScore': None})
    return result


def _get_assessment_levels():
    """获取测评等级分布（从report字段提取等级）"""
    assessments = Assessment.query.all()
    level_counts = {}
    for a in assessments:
        level = '未知'
        if a.report:
            # report格式: "评估等级: 正常\n..."
            import re
            m = re.search(r'评估等级:\s*(\S+)', a.report)
            if m:
                level = m.group(1)
        level_counts[level] = level_counts.get(level, 0) + 1
    return [{'name': l, 'count': c} for l, c in level_counts.items()]


def _get_consult_monthly():
    """获取近6月咨询统计"""
    now = datetime.now()
    result = []
    for i in range(5, -1, -1):
        m = now.month - i
        y = now.year
        if m <= 0:
            m += 12; y -= 1
        count = Appointment.query.filter(
            extract('year', Appointment.created_at) == y,
            extract('month', Appointment.created_at) == m,
            Appointment.status == 'completed'
        ).count()
        result.append({'month': f'{y}-{m:02d}', 'count': count})
    return result


def _get_resource_stats():
    """获取资源分类统计"""
    cat_map = {'article': '文章', 'video': '视频', 'audio': '音频', 'tool': '工具'}
    stats = db.session.query(Resource.category, func.count(Resource.id)).group_by(Resource.category).all()
    return [{'name': cat_map.get(c, c), 'count': n} for c, n in stats]


@bp.route('/export', methods=['GET'])
@admin_required
def export_data():
    """导出统计数据为Excel"""
    import io, csv
    from flask import Response

    export_type = request.args.get('type', 'students')
    si = io.StringIO()
    writer = csv.writer(si)

    if export_type == 'students':
        writer.writerow(['学号', '姓名', '学院', '班级', '年级', '性别', '手机', '邮箱', '注册时间'])
        students = User.query.filter_by(role='student').all()
        for u in students:
            sp = u.student_profile
            writer.writerow([
                sp.student_no if sp else '', u.real_name or '', sp.college if sp else '',
                sp.class_name if sp else '', sp.grade if sp else '', sp.gender if sp else '',
                u.phone or '', u.email or '',
                u.created_at.strftime('%Y-%m-%d %H:%M:%S') if u.created_at else ''
            ])
    elif export_type == 'assessments':
        writer.writerow(['学生姓名', '量表名称', '总分', '等级', '测评时间'])
        assessments = Assessment.query.order_by(Assessment.created_at.desc()).all()
        for a in assessments:
            d = a.to_dict()
            writer.writerow([
                a.user.real_name if a.user else '', d['scaleName'],
                d['totalScore'], d['level'],
                d['createdAt'] or ''
            ])
    elif export_type == 'alerts':
        writer.writerow(['学生姓名', '学号', '预警等级', '预警类型', '原因', '状态', '触发时间'])
        alerts = Alert.query.order_by(Alert.created_at.desc()).all()
        for a in alerts:
            d = a.to_dict()
            writer.writerow([
                d['studentName'], d['studentNo'], d['level'],
                d['alertType'], d['reason'], d['status'],
                d['createdAt'] or ''
            ])
    elif export_type == 'appointments':
        writer.writerow(['学生姓名', '咨询师', '预约日期', '时间段', '原因', '状态', '评分', '反馈'])
        appts = Appointment.query.order_by(Appointment.created_at.desc()).all()
        for a in appts:
            d = a.to_dict()
            writer.writerow([
                d['studentName'], d['counselorName'], d['scheduleDate'],
                d['scheduleTime'], d['reason'] or '', d['status'],
                d['rating'] or '', d['feedback'] or ''
            ])
    else:
        writer.writerow(['提示'])
        writer.writerow(['未知导出类型'])

    output = si.getvalue()
    # BOM for Excel to recognize UTF-8
    resp = Response('\ufeff' + output, mimetype='text/csv; charset=utf-8')
    resp.headers['Content-Disposition'] = f'attachment; filename=export_{export_type}.csv'
    return resp
