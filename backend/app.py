# -*- coding: utf-8 -*-
"""Flask应用入口"""
import os
from flask import Flask
from flask_cors import CORS
from config import Config
from models import db
from routes import register_routes

def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    app.config.from_object(Config)

    # 初始化扩展
    db.init_app(app)
    CORS(app, supports_credentials=True)

    # 确保上传目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # 注册路由
    register_routes(app)

    # 创建数据库表
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    print('后端服务启动: http://localhost:8081')
    app.run(host='0.0.0.0', port=8081, debug=True)
