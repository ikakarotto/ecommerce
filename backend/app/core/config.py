"""
应用配置模块

管理应用程序的所有配置项，包括数据库连接、JWT设置等。
配置项可以从环境变量中读取，也可以使用默认值。
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类
    
    使用 Pydantic BaseSettings 管理配置，支持从环境变量读取
    """
    
    APP_NAME: str = "简易电商后端"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/ecommerce"
    
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
