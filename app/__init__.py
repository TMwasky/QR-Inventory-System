import os
from flask import Flask
from app.config import Config, DevelopmentConfig, ProductionConfig
from app.extensions import db, migrate, login_manager

print("This run!!!")


def create_app(config_class=Config):
    app = Flask(__name__)

    # Load configuration based on environment
    env = os.environ.get("FLASK_ENV", "development")
    if env == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    # initialize Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from app.models import User, Device, DeviceLog

    # Register Blueprints
    from app.blueprints.auth.routes import auth_bp
    from app.blueprints.devices.routes import devices_bp
    from app.blueprints.admin.routes import admin_bp
    from flask import render_template

    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(devices_bp, url_prefix="/devices")

    # Root route redirect or home
    @app.route("/")
    def index():
        return render_template("base.html")

    return app
