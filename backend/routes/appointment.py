# -*- coding: utf-8 -*-
"""预约相关路由 - 预约管理 + 排班管理"""
from flask import Blueprint, request
from models import db, Appointment, Schedule, User, Notification
from utils.auth import login_required, counselor_required
from utils.response import success, error, page_response
from datetime import datetime
from sqlalchemy import func

bp = Blueprint('appointment', __name__)


@bp.route('/list', methods=['GET'])
@bp.route('/my', methods=['GET'])
@login_required
def appointment_list():
    """获取预约列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    status = request.args.get('status', '')

    if request.user_role == 'student':
        query = Appointment.query.filter_by(student_id=request.user_id)
    elif request.user_role == 'counselor':
        query = Appointment.query.filter_by(counselor_id=request.user_id)
    else:
        query = Appointment.query

    if status:
        query = query.filter_by(status=status)
    query = query.order_by(Appointment.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/create', methods=['POST'])
@bp.route('/', methods=['POST'], strict_slashes=False)
@login_required
def create_appointment():
    """创建预约（学生）"""
    data = request.get_json()
    counselor_id = data.get('counselorId') or data.get('counselor_id')
    schedule_id = data.get('scheduleId') or data.get('schedule_id')
    schedule_date = data.get('scheduleDate') or data.get('appointmentDate') or data.get('schedule_date')
    schedule_time = data.get('scheduleTime') or data.get('timeSlot') or data.get('schedule_time', '')
    reason = data.get('reason', '')

    if not counselor_id or not schedule_date:
        return error('咨询师和预约日期不能为空')

    appointment_date = datetime.strptime(schedule_date, '%Y-%m-%d').date()
    matched_schedule = None
    if schedule_id:
        matched_schedule = Schedule.query.get(schedule_id)
        if not matched_schedule or matched_schedule.counselor_id != int(counselor_id):
            return error('排班不存在')
    elif schedule_time:
        weekday = appointment_date.isoweekday()
        parts = [part.strip() for part in schedule_time.replace(' - ', '-').split('-', 1)]
        start_time = parts[0] if parts else ''
        end_time = parts[1] if len(parts) > 1 else ''
        matched_schedule = Schedule.query.filter_by(
            counselor_id=counselor_id,
            weekday=weekday,
            start_time=start_time,
            end_time=end_time
        ).first()
    if matched_schedule:
        existing_count = Appointment.query.filter_by(
            counselor_id=counselor_id,
            schedule_date=appointment_date,
            schedule_time=schedule_time
        ).filter(Appointment.status.in_(['pending', 'confirmed', 'completed'])).count()
        if existing_count >= matched_schedule.max_capacity:
            return error('该时段预约人数已满')

    appointment = Appointment(
        student_id=request.user_id, counselor_id=counselor_id,
        schedule_date=appointment_date,
        schedule_time=schedule_time, reason=reason
    )
    db.session.add(appointment)

    # 发送通知给咨询师
    student = User.query.get(request.user_id)
    notif = Notification(
        user_id=counselor_id, title='新预约申请',
        content=f'{student.real_name or student.username} 申请了 {schedule_date} {schedule_time} 的心理咨询预约',
        type='appointment'
    )
    db.session.add(notif)
    db.session.commit()
    return success(appointment.to_dict(), '预约提交成功')


@bp.route('/<int:appt_id>/confirm', methods=['PUT'])
@counselor_required
def confirm_appointment(appt_id):
    """确认预约（咨询师）"""
    appt = Appointment.query.get(appt_id)
    if not appt:
        return error('预约不存在')
    appt.status = 'confirmed'
    # 通知学生
    notif = Notification(
        user_id=appt.student_id, title='预约已确认',
        content=f'您 {appt.schedule_date} {appt.schedule_time} 的心理咨询预约已被确认',
        type='appointment'
    )
    db.session.add(notif)
    db.session.commit()
    return success(appt.to_dict(), '已确认')


@bp.route('/<int:appt_id>/reject', methods=['PUT'])
@counselor_required
def reject_appointment(appt_id):
    """拒绝预约（咨询师）"""
    appt = Appointment.query.get(appt_id)
    if not appt:
        return error('预约不存在')
    data = request.get_json()
    appt.status = 'cancelled'
    notif = Notification(
        user_id=appt.student_id, title='预约已拒绝',
        content=f'您 {appt.schedule_date} {appt.schedule_time} 的心理咨询预约已被拒绝。{data.get("reason", "")}',
        type='appointment'
    )
    db.session.add(notif)
    db.session.commit()
    return success(appt.to_dict(), '已拒绝')


@bp.route('/<int:appt_id>/complete', methods=['PUT'])
@counselor_required
def complete_appointment(appt_id):
    """完成预约（咨询师）"""
    appt = Appointment.query.get(appt_id)
    if not appt:
        return error('预约不存在')
    appt.status = 'completed'
    db.session.commit()
    return success(appt.to_dict(), '已完成')


@bp.route('/<int:appt_id>/cancel', methods=['PUT'])
@login_required
def cancel_appointment(appt_id):
    """取消预约"""
    appt = Appointment.query.get(appt_id)
    if not appt:
        return error('预约不存在')
    if appt.status in ('completed', 'cancelled'):
        return error('当前状态不可取消')
    appt.status = 'cancelled'
    db.session.commit()
    return success(appt.to_dict(), '已取消')


@bp.route('/<int:appt_id>/feedback', methods=['PUT', 'POST'])
@login_required
def feedback_appointment(appt_id):
    """预约反馈（学生）"""
    appt = Appointment.query.get(appt_id)
    if not appt or appt.student_id != request.user_id:
        return error('无权操作')
    data = request.get_json()
    appt.feedback = data.get('feedback') or data.get('content', '')
    appt.rating = data.get('rating', 0)
    db.session.commit()
    return success(appt.to_dict(), '反馈成功')


# ========== 排班管理 ==========

@bp.route('/schedule/list', methods=['GET'])
@bp.route('/schedule/my', methods=['GET'])
@login_required
def schedule_list():
    """获取排班列表"""
    counselor_id = request.args.get('counselorId', type=int)
    if request.user_role == 'counselor' and not counselor_id:
        counselor_id = request.user_id
    query = Schedule.query
    if counselor_id:
        query = query.filter_by(counselor_id=counselor_id)
    schedules = query.order_by(Schedule.weekday, Schedule.start_time).all()
    return success([s.to_dict() for s in schedules])


@bp.route('/schedule/<int:counselor_id>', methods=['GET'])
@login_required
def schedule_by_counselor(counselor_id):
    """获取指定咨询师的排班"""
    schedules = Schedule.query.filter_by(counselor_id=counselor_id).order_by(Schedule.weekday, Schedule.start_time).all()
    return success([s.to_dict() for s in schedules])


@bp.route('/schedule/create', methods=['POST'])
@bp.route('/schedule', methods=['POST'], strict_slashes=False)
@counselor_required
def create_schedule():
    """创建排班"""
    data = request.get_json()
    schedule = Schedule(
        counselor_id=request.user_id,
        weekday=data.get('weekday'),
        start_time=data.get('startTime'),
        end_time=data.get('endTime'),
        max_capacity=data.get('maxCapacity', data.get('maxSlots', 3))
    )
    db.session.add(schedule)
    db.session.commit()
    return success(schedule.to_dict(), '创建成功')


@bp.route('/schedule/<int:schedule_id>', methods=['PUT'])
@counselor_required
def update_schedule(schedule_id):
    """更新排班"""
    schedule = Schedule.query.get(schedule_id)
    if not schedule:
        return error('排班不存在')
    data = request.get_json()
    schedule.weekday = data.get('weekday', schedule.weekday)
    schedule.start_time = data.get('startTime', schedule.start_time)
    schedule.end_time = data.get('endTime', schedule.end_time)
    schedule.max_capacity = data.get('maxCapacity', data.get('maxSlots', schedule.max_capacity))
    db.session.commit()
    return success(schedule.to_dict(), '更新成功')


@bp.route('/schedule/<int:schedule_id>', methods=['DELETE'])
@counselor_required
def delete_schedule(schedule_id):
    """删除排班"""
    schedule = Schedule.query.get(schedule_id)
    if not schedule:
        return error('排班不存在')
    db.session.delete(schedule)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/counselors', methods=['GET'])
@login_required
def counselor_list():
    """获取咨询师列表（含排班信息）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)

    query = User.query.filter_by(role='counselor', status=1)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    result = []
    for user in pagination.items:
        data = user.to_dict()
        data['schedules'] = [s.to_dict() for s in user.schedules]
        # 计算咨询师平均评分
        ratings = db.session.query(func.avg(Appointment.rating), func.count(Appointment.rating)).filter(
            Appointment.counselor_id == user.id, Appointment.rating.isnot(None)
        ).first()
        data['avgRating'] = round(float(ratings[0]), 1) if ratings[0] else None
        data['ratingCount'] = ratings[1] or 0
        result.append(data)

    return success({
        'list': result, 'total': pagination.total,
        'page': page, 'perPage': per_page
    })
