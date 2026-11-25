# -*- coding: utf-8 -*-
"""认证相关路由 - 登录、注册、个人信息"""
from flask import Blueprint, request
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, StudentProfile, CounselorProfile
from utils.auth import generate_token, login_required
from utils.response import success, error
from datetime import datetime, timedelta
import threading

bp = Blueprint('auth', __name__)

# 登录失败计数器 {username: {'count': n, 'locked_until': datetime}}
_login_attempts = {}
_lock = threading.Lock()
MAX_LOGIN_FAILURES = 5
LOCK_DURATION = timedelta(minutes=15)


def _check_login_lock(username):
    """检查账户是否被锁定"""
    with _lock:
        info = _login_attempts.get(username)
        if not info:
            return False, 0
        if info.get('locked_until') and datetime.now() < info['locked_until']:
            remaining = int((info['locked_until'] - datetime.now()).total_seconds() / 60) + 1
            return True, remaining
        if info.get('locked_until') and datetime.now() >= info['locked_until']:
            del _login_attempts[username]
            return False, 0
        return False, 0


def _record_login_failure(username):
    """记录登录失败"""
    with _lock:
        info = _login_attempts.setdefault(username, {'count': 0})
        info['count'] += 1
        if info['count'] >= MAX_LOGIN_FAILURES:
            info['locked_until'] = datetime.now() + LOCK_DURATION
            return True, int(LOCK_DURATION.total_seconds() / 60)
        return False, MAX_LOGIN_FAILURES - info['count']


def _clear_login_failures(username):
    """登录成功清除失败记录"""
    with _lock:
        _login_attempts.pop(username, None)


@bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    if not username or not password:
        return error('用户名和密码不能为空')

    # 检查是否被锁定
    locked, minutes = _check_login_lock(username)
    if locked:
        return error(f'登录失败次数过多，账号已锁定，请{minutes}分钟后再试')

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        is_locked, remaining = _record_login_failure(username)
        if is_locked:
            return error(f'登录失败次数过多，账号已锁定{int(LOCK_DURATION.total_seconds() / 60)}分钟')
        return error(f'用户名或密码错误，还可尝试{remaining}次')
    if user.status != 1:
        return error('账号已被禁用')

    _clear_login_failures(username)
    token = generate_token(user.id, user.role)
    return success({'token': token, 'user': user.to_dict()})


@bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    real_name = data.get('realName', '')
    phone = data.get('phone', '')
    email = data.get('email', '')
    role = data.get('role', 'student')

    if not username or not password:
        return error('用户名和密码不能为空')
    if len(password) < 6:
        return error('密码长度不能少于6位')
    if User.query.filter_by(username=username).first():
        return error('用户名已存在')

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        real_name=real_name, phone=phone, email=email, role=role
    )
    db.session.add(user)
    db.session.flush()  # 获取user.id

    # 根据角色创建附属信息
    if role == 'student':
        sp = StudentProfile(
            user_id=user.id,
            student_no=data.get('studentNo', ''),
            college=data.get('college', ''),
            class_name=data.get('className', ''),
            grade=data.get('grade', ''),
            gender=data.get('gender', '')
        )
        db.session.add(sp)
    elif role == 'counselor':
        cp = CounselorProfile(
            user_id=user.id,
            staff_no=data.get('staffNo', ''),
            specialty=data.get('specialty', ''),
            title=data.get('title', ''),
            bio=data.get('bio', '')
        )
        db.session.add(cp)

    db.session.commit()
    return success(msg='注册成功')


@bp.route('/info', methods=['GET'])
@login_required
def get_info():
    """获取当前用户信息"""
    user = User.query.get(request.user_id)
    if not user:
        return error('用户不存在', 404)
    return success(user.to_dict())


@bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    """更新个人信息"""
    user = User.query.get(request.user_id)
    if not user:
        return error('用户不存在', 404)

    data = request.get_json()
    user.real_name = data.get('realName', user.real_name)
    user.phone = data.get('phone', user.phone)
    user.email = data.get('email', user.email)
    user.avatar = data.get('avatar', user.avatar)

    # 更新角色特有信息
    if user.role == 'student' and user.student_profile:
        sp = user.student_profile
        sp.student_no = data.get('studentNo', sp.student_no)
        sp.college = data.get('college', sp.college)
        sp.class_name = data.get('className', sp.class_name)
        sp.grade = data.get('grade', sp.grade)
        sp.gender = data.get('gender', sp.gender)
    elif user.role == 'counselor' and user.counselor_profile:
        cp = user.counselor_profile
        cp.staff_no = data.get('staffNo', cp.staff_no)
        cp.specialty = data.get('specialty', cp.specialty)
        cp.title = data.get('title', cp.title)
        cp.bio = data.get('bio', cp.bio)

    db.session.commit()
    return success(user.to_dict())


@bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    """修改密码"""
    user = User.query.get(request.user_id)
    data = request.get_json()
    old_pwd = data.get('oldPassword', '')
    new_pwd = data.get('newPassword', '')

    if not check_password_hash(user.password_hash, old_pwd):
        return error('原密码错误')
    if len(new_pwd) < 6:
        return error('新密码长度不能少于6位')

    user.password_hash = generate_password_hash(new_pwd)
    db.session.commit()
    return success(msg='密码修改成功')


@bp.route('/avatar', methods=['POST'])
@login_required
def update_avatar():
    """更新头像"""
    user = User.query.get(request.user_id)
    data = request.get_json()
    avatar = data.get('avatar', '')
    if avatar:
        user.avatar = avatar
        db.session.commit()
    return success(user.to_dict())
