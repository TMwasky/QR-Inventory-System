import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))  # Gets the 'app' folder path
rootdir = os.path.dirname(basedir)  # Gets the project root path


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or ("dev-key-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # K8s will provide the DATABASE_URL
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL"
    ) or "sqlite:///" + os.path.join(rootdir, "app.db")

    # Session Security
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # Enforce HTTPS in production
    SESSION_COOKIE_SECURE = True
