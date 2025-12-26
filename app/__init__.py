from flask import Flask
from .extensions import login_manager, csrf
from .config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .views import bp as views_bp
    from .auth import bp as auth_bp

    app.register_blueprint(views_bp)
    app.register_blueprint(auth_bp)
    return app
