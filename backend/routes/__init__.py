# -*- coding: utf-8 -*-
"""路由注册"""

def register_routes(app):
    """注册所有蓝图路由"""
    from routes.auth import bp as auth_bp
    from routes.diary import bp as diary_bp
    from routes.scale import bp as scale_bp
    from routes.appointment import bp as appointment_bp
    from routes.admin import bp as admin_bp
    from routes.resource import bp as resource_bp
    from routes.notification import bp as notification_bp
    from routes.system import bp as system_bp
    from routes.upload import bp as upload_bp
    from routes.dashboard import bp as dashboard_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(diary_bp, url_prefix='/api/diary')
    app.register_blueprint(scale_bp, url_prefix='/api/scale')
    app.register_blueprint(appointment_bp, url_prefix='/api/appointment')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(resource_bp, url_prefix='/api/resource')
    app.register_blueprint(notification_bp, url_prefix='/api/notification')
    app.register_blueprint(system_bp, url_prefix='/api/system')
    app.register_blueprint(upload_bp, url_prefix='/api/upload')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
