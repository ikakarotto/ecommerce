"""
用户数据模型

定义用户相关的数据库表结构，包括：
- UserRole: 用户角色枚举
- User: 用户表模型
"""

from sqlalchemy import Column, Integer, String, DateTime, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class UserRole(str, enum.Enum):
    """用户角色枚举
    
    定义系统中的用户角色类型
    """
    USER = "user"  # 普通用户
    ADMIN = "admin"  # 管理员


class User(Base):
    """用户表模型
    
    存储用户的基本信息和认证信息
    """
    __tablename__ = "users"
    __table_args__ = {"comment": "用户表，存储用户基本信息和认证信息"}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="用户ID")
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    email = Column(String(100), unique=True, index=True, nullable=False, comment="邮箱")
    hashed_password = Column(String(255), nullable=False, comment="加密后的密码")
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False, comment="用户角色")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否激活")
    last_login_at = Column(DateTime(timezone=True), nullable=True, comment="最后登录时间")
    last_logout_at = Column(DateTime(timezone=True), nullable=True, comment="最后登出时间")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")

    cart_items = relationship("Cart", back_populates="user", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        """用户对象的字符串表示"""
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"
