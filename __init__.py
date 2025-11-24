import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        SECRET_KEY="change-this-secret-key",
        SQLALCHEMY_DATABASE_URI="sqlite:///secureshop.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        UPLOAD_FOLDER=os.path.join("app", "static", "uploads", "reviews"),
        MAX_CONTENT_LENGTH=2 * 1024 * 1024  # 2MB
    )

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"

    from . import models  # noqa
    with app.app_context():
        db.create_all()

    from .auth_routes import auth_bp
    from .shop_routes import shop_bp
    from .seller_routes import seller_bp
    from .admin_routes import admin_bp
    from .order_routes import order_bp
    from .security import log_request

    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(seller_bp, url_prefix="/seller")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(order_bp, url_prefix="/orders")

    app.before_request(log_request)

    return app
