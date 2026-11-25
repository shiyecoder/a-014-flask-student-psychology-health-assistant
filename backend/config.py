# -*- coding: utf-8 -*-
"""系统配置文件"""
import os

class Config:
    # 密钥配置
    SECRET_KEY = 'mental-health-helper-secret-key-2026'
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/mental_health?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mental_health_uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    # JWT配置
    JWT_EXPIRATION = 24 * 60 * 60  # 24小时
    # 允许的图片扩展名
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    # 允许的文件扩展名（资源上传）
    ALLOWED_FILE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx', 'mp3', 'mp4', 'avi', 'mov', 'zip', 'rar', 'txt'}
