import os
from datetime import timedelta


class Config:
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD')
    DB_NAME = os.environ.get('DB_NAME', 'fitness')

    if not DB_PASSWORD:
        raise RuntimeError('DB_PASSWORD environment variable is required')

    SQLALCHEMY_DATABASE_URI = (
        f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4'
    )

    APP_PASSWORD = os.environ.get('APP_PASSWORD', '123456')
    SECRET_KEY = os.environ.get('SECRET_KEY', 'fitness-secret-key-change-me')
    PERMANENT_SESSION_LIFETIME = timedelta(days=30)
