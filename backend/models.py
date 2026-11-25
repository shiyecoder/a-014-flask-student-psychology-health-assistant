# -*- coding: utf-8 -*-
"""数据库模型定义"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, time
import json

db = SQLAlchemy()

# 情绪类型英转中映射
EMOTION_LABEL = {'positive': '积极', 'negative': '消极', 'neutral': '中性'}


def emotion_label(t):
    return EMOTION_LABEL.get(t, t) if t else None


class User(db.Model):
    """用户表"""
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    real_name = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    avatar = db.Column(db.String(256))
    role = db.Column(db.String(20), nullable=False, default='student')
    status = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, lazy=True, cascade='all,delete-orphan')
    counselor_profile = db.relationship('CounselorProfile', backref='user', uselist=False, lazy=True, cascade='all,delete-orphan')

    def to_dict(self):
        data = {
            'id': self.id, 'username': self.username, 'realName': self.real_name,
            'phone': self.phone, 'email': self.email, 'avatar': self.avatar,
            'role': self.role, 'status': self.status,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }
        if self.student_profile:
            sp = self.student_profile
            data.update({'studentNo': sp.student_no, 'college': sp.college,
                         'className': sp.class_name, 'grade': sp.grade, 'gender': sp.gender})
        if self.counselor_profile:
            cp = self.counselor_profile
            data.update({'staffNo': cp.staff_no, 'specialty': cp.specialty,
                         'title': cp.title, 'bio': cp.bio})
        return data


class StudentProfile(db.Model):
    """学生信息表"""
    __tablename__ = 'student_profile'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_no = db.Column(db.String(50))
    college = db.Column(db.String(100))
    class_name = db.Column(db.String(50))
    grade = db.Column(db.String(20))
    gender = db.Column(db.String(10))


class CounselorProfile(db.Model):
    """咨询师信息表"""
    __tablename__ = 'counselor_profile'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    staff_no = db.Column(db.String(50))
    specialty = db.Column(db.String(256))
    title = db.Column(db.String(50))
    bio = db.Column(db.Text)


class Menu(db.Model):
    """菜单表"""
    __tablename__ = 'menu'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    path = db.Column(db.String(100))
    component = db.Column(db.String(100))
    icon = db.Column(db.String(50))
    parent_id = db.Column(db.Integer, default=0)
    sort_order = db.Column(db.Integer, default=0)
    visible = db.Column(db.SmallInteger, default=1)
    status = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'path': self.path,
            'component': self.component, 'icon': self.icon,
            'parentId': self.parent_id, 'sortOrder': self.sort_order,
            'visible': self.visible, 'status': self.status,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class Role(db.Model):
    """角色表"""
    __tablename__ = 'role'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(256))
    status = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'code': self.code,
            'description': self.description, 'status': self.status,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class RoleMenu(db.Model):
    """角色菜单关联表"""
    __tablename__ = 'role_menu'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=False)
    menu_id = db.Column(db.Integer, db.ForeignKey('menu.id'), nullable=False)


class Scale(db.Model):
    """心理量表"""
    __tablename__ = 'scale'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    question_count = db.Column(db.Integer, default=0)
    estimated_time = db.Column(db.Integer, default=0)
    status = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'description': self.description,
            'questionCount': self.question_count, 'estimatedTime': self.estimated_time,
            'status': self.status,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class ScaleQuestion(db.Model):
    """量表题目"""
    __tablename__ = 'scale_question'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    scale_id = db.Column(db.Integer, db.ForeignKey('scale.id'), nullable=False)
    question_no = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Text, nullable=False)
    options = db.Column(db.Text)  # JSON字符串
    factor = db.Column(db.String(50))

    def to_dict(self):
        return {
            'id': self.id, 'scaleId': self.scale_id, 'questionNo': self.question_no,
            'sortOrder': self.question_no,
            'content': self.content,
            'options': json.loads(self.options) if self.options else [],
            'factor': self.factor,
        }


class Assessment(db.Model):
    """测评记录"""
    __tablename__ = 'assessment'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    scale_id = db.Column(db.Integer, db.ForeignKey('scale.id'), nullable=False)
    answers = db.Column(db.Text)  # JSON
    total_score = db.Column(db.Float)
    factor_scores = db.Column(db.Text)  # JSON
    report = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)

    user = db.relationship('User', backref='assessments', lazy=True)
    scale = db.relationship('Scale', backref='assessments', lazy=True)

    def to_dict(self):
        parsed_answers = json.loads(self.answers) if self.answers else {}
        answer_list = []
        if isinstance(parsed_answers, dict):
            for key in sorted(parsed_answers.keys(), key=lambda item: int(item) if str(item).isdigit() else str(item)):
                answer_list.append({'questionNo': key, 'answer': parsed_answers[key]})
        # 从report文本中提取等级
        level = '已完成'
        if self.report:
            import re
            m = re.search(r'评估等级:\s*(\S+)', self.report)
            if m:
                level = m.group(1)
        return {
            'id': self.id, 'userId': self.user_id, 'scaleId': self.scale_id,
            'scaleName': self.scale.name if self.scale else '',
            'answers': parsed_answers,
            'answerList': answer_list,
            'totalScore': self.total_score,
            'factorScores': json.loads(self.factor_scores) if self.factor_scores else {},
            'report': self.report, 'level': level,
            'suggestion': self.report,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class Diary(db.Model):
    """心情日记"""
    __tablename__ = 'diary'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), default='')
    content = db.Column(db.Text, nullable=False)
    images = db.Column(db.Text)  # JSON数组
    mood_tag = db.Column(db.String(20))
    privacy = db.Column(db.String(10), default='private')
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    user = db.relationship('User', backref='diaries', lazy=True)
    sentiment = db.relationship('SentimentResult', backref='diary', uselist=False, lazy=True, cascade='all,delete-orphan')

    def to_dict(self):
        return {
            'id': self.id, 'userId': self.user_id,
            'username': self.user.real_name or self.user.username if self.user else '',
            'authorName': self.user.real_name or self.user.username if self.user else '',
            'userAvatar': self.user.avatar if self.user else None,
            'authorAvatar': self.user.avatar if self.user else None,
            'title': self.title or '', 'content': self.content,
            'images': json.loads(self.images) if self.images else [],
            'moodTag': self.mood_tag, 'privacy': self.privacy, 'likes': self.likes,
            'likeCount': self.likes,
            'sentimentScore': self.sentiment.score if self.sentiment else None,
            'emotionType': emotion_label(self.sentiment.emotion_type) if self.sentiment else None,
            'emotionTag': emotion_label(self.sentiment.emotion_type) if self.sentiment else None,
            'isPublic': 1 if self.privacy == 'public' else 0,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updatedAt': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
        }


class SentimentResult(db.Model):
    """情感分析结果"""
    __tablename__ = 'sentiment_result'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    diary_id = db.Column(db.Integer, db.ForeignKey('diary.id'), nullable=False)
    score = db.Column(db.Float)
    emotion_type = db.Column(db.String(20))
    keywords = db.Column(db.String(512))
    analyzed_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'diaryId': self.diary_id, 'score': self.score,
            'emotionType': emotion_label(self.emotion_type), 'keywords': self.keywords,
            'analyzedAt': self.analyzed_at.strftime('%Y-%m-%d %H:%M:%S') if self.analyzed_at else None,
        }


class Resource(db.Model):
    """推荐资源"""
    __tablename__ = 'resource'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text)
    file_url = db.Column(db.String(512))
    file_name = db.Column(db.String(256))
    cover_image = db.Column(db.String(256))
    category = db.Column(db.String(50))
    tags = db.Column(db.String(256))
    status = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'title': self.title, 'type': self.type,
            'content': self.content, 'fileUrl': self.file_url or '',
            'fileName': self.file_name or '',
            'downloadUrl': f'/api/resource/{self.id}/download' if self.file_url else '',
            'coverImage': self.cover_image,
            'category': self.category, 'tags': self.tags, 'status': self.status,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class Schedule(db.Model):
    """咨询师排班"""
    __tablename__ = 'schedule'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    counselor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    weekday = db.Column(db.SmallInteger, nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    max_capacity = db.Column(db.Integer, default=3)

    counselor = db.relationship('User', backref='schedules', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'counselorId': self.counselor_id,
            'counselorName': self.counselor.real_name if self.counselor else '',
            'weekday': self.weekday,
            'startTime': self.start_time, 'endTime': self.end_time,
            'maxCapacity': self.max_capacity,
            'maxSlots': self.max_capacity,
        }


class Appointment(db.Model):
    """预约记录"""
    __tablename__ = 'appointment'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    counselor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    schedule_date = db.Column(db.Date, nullable=False)
    schedule_time = db.Column(db.String(50))
    reason = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    feedback = db.Column(db.Text)
    rating = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    student = db.relationship('User', foreign_keys=[student_id], backref='student_appointments', lazy=True)
    counselor = db.relationship('User', foreign_keys=[counselor_id], backref='counselor_appointments', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'studentId': self.student_id, 'counselorId': self.counselor_id,
            'studentName': self.student.real_name or self.student.username if self.student else '',
            'counselorName': self.counselor.real_name or self.counselor.username if self.counselor else '',
            'scheduleDate': self.schedule_date.strftime('%Y-%m-%d') if self.schedule_date else None,
            'appointmentDate': self.schedule_date.strftime('%Y-%m-%d') if self.schedule_date else None,
            'scheduleTime': self.schedule_time, 'timeSlot': self.schedule_time,
            'reason': self.reason,
            'status': self.status, 'feedback': self.feedback, 'rating': self.rating,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class Notification(db.Model):
    """通知消息"""
    __tablename__ = 'notification'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    type = db.Column(db.String(20))
    is_read = db.Column(db.SmallInteger, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'userId': self.user_id, 'title': self.title,
            'content': self.content, 'type': self.type, 'isRead': self.is_read,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class Alert(db.Model):
    """预警记录"""
    __tablename__ = 'alert'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    alert_type = db.Column(db.String(50))
    alert_level = db.Column(db.String(20))
    reason = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    handled_by = db.Column(db.Integer)
    handle_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    student = db.relationship('User', backref='alerts', lazy=True)

    def to_dict(self):
        status_map = {'active': 'pending', 'resolved': 'handled', 'dismissed': 'ignored'}
        level_map = {'normal': '低', 'important': '中', 'urgent': '高'}
        student_no = ''
        if self.student and self.student.student_profile:
            student_no = self.student.student_profile.student_no or ''
        return {
            'id': self.id, 'studentId': self.student_id,
            'studentName': self.student.real_name or self.student.username if self.student else '',
            'studentNo': student_no,
            'alertType': self.alert_type, 'alertLevel': self.alert_level,
            'level': level_map.get(self.alert_level, self.alert_level),
            'reason': self.reason, 'status': status_map.get(self.status, self.status),
            'handledBy': self.handled_by, 'handleNote': self.handle_note,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class AlertConfig(db.Model):
    """预警规则配置"""
    __tablename__ = 'alert_config'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), default='')
    config_key = db.Column(db.String(50), unique=True, nullable=False)
    config_value = db.Column(db.String(256), nullable=False)
    description = db.Column(db.String(256))
    level = db.Column(db.String(20), default='中')
    enabled = db.Column(db.SmallInteger, default=1)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name or self.config_key,
            'configKey': self.config_key,
            'conditionType': self.config_key,
            'threshold': float(self.config_value) if self.config_value and self.config_value.replace('.', '').isdigit() else self.config_value,
            'configValue': self.config_value,
            'conditionDesc': self.description, 'description': self.description,
            'level': self.level or '中', 'enabled': self.enabled if self.enabled is not None else 1,
            'updatedAt': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
        }


class DiaryLike(db.Model):
    """日记点赞"""
    __tablename__ = 'diary_like'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    diary_id = db.Column(db.Integer, db.ForeignKey('diary.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    __table_args__ = (db.UniqueConstraint('diary_id', 'user_id'),)


class DiaryComment(db.Model):
    """日记评论"""
    __tablename__ = 'diary_comment'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    diary_id = db.Column(db.Integer, db.ForeignKey('diary.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    user = db.relationship('User', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'diaryId': self.diary_id, 'userId': self.user_id,
            'username': self.user.real_name or self.user.username if self.user else '',
            'authorName': self.user.real_name or self.user.username if self.user else '',
            'userAvatar': self.user.avatar if self.user else None,
            'authorAvatar': self.user.avatar if self.user else None,
            'content': self.content,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class RecommendationLog(db.Model):
    """推荐记录"""
    __tablename__ = 'recommendation_log'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey('resource.id'), nullable=False)
    emotion_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.now)

    user = db.relationship('User', lazy=True)
    resource = db.relationship('Resource', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'userId': self.user_id, 'resourceId': self.resource_id,
            'emotionScore': self.emotion_score,
            'userName': self.user.real_name if self.user else '',
            'resourceTitle': self.resource.title if self.resource else '',
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }
