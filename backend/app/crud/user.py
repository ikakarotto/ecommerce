"""
用户相关的 CRUD 操作

提供用户数据的创建、读取、更新、删除操作，包括：
- 用户查询（按ID、用户名、邮箱）
- 用户列表查询
- 用户创建、更新、删除
- 用户认证
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password
from app.crud.invite_code import validate_invite_code, use_invite_code


def get_user(db: Session, user_id: int) -> Optional[User]:
    """根据用户ID获取用户
    
    Args:
        db: 数据库会话
        user_id: 用户ID
    
    Returns:
        用户对象，如果不存在则返回 None
    """
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """根据用户名获取用户
    
    Args:
        db: 数据库会话
        username: 用户名
    
    Returns:
        用户对象，如果不存在则返回 None
    """
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """根据邮箱获取用户
    
    Args:
        db: 数据库会话
        email: 邮箱地址
    
    Returns:
        用户对象，如果不存在则返回 None
    """
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """获取用户列表
    
    Args:
        db: 数据库会话
        skip: 跳过的记录数（分页）
        limit: 返回的记录数限制
    
    Returns:
        用户列表
    """
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user: UserCreate) -> User:
    """创建新用户
    
    创建新用户时需要验证邀请码的有效性，并标记邀请码为已使用
    
    Args:
        db: 数据库会话
        user: 用户创建数据（包含用户名、邮箱、密码和邀请码）
    
    Returns:
        创建的用户对象
    
    Raises:
        ValueError: 如果邀请码无效
    """
    # 验证邀请码
    if not validate_invite_code(db, user.invite_code):
        raise ValueError("无效的邀请码")
    
    # 创建用户
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # 使用邀请码
    use_invite_code(db, user.invite_code, db_user.id)
    
    return db_user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
    """更新用户信息
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        user_update: 用户更新数据
    
    Returns:
        更新后的用户对象，如果用户不存在则返回 None
    """
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """删除用户
    
    Args:
        db: 数据库会话
        user_id: 用户ID
    
    Returns:
        是否删除成功
    """
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    
    db.delete(db_user)
    db.commit()
    return True


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """用户认证
    
    验证用户名或邮箱和密码是否正确
    
    Args:
        db: 数据库会话
        username: 用户名或邮箱
        password: 密码
    
    Returns:
        认证成功的用户对象，如果认证失败则返回 None
    """
    # 先尝试用用户名查找
    user = get_user_by_username(db, username=username)
    
    # 如果用户名找不到，尝试用邮箱查找
    if not user:
        user = get_user_by_email(db, email=username)
    
    # 如果还是找不到用户或密码错误，返回 None
    if not user or not verify_password(password, user.hashed_password):
        return None
    
    return user


def update_last_login(db: Session, user_id: int, login_time: datetime) -> bool:
    """更新用户最后登录时间
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        login_time: 登录时间
    
    Returns:
        是否更新成功
    """
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    
    db_user.last_login_at = login_time
    db.commit()
    return True


def update_last_logout(db: Session, user_id: int, logout_time: datetime) -> bool:
    """更新用户最后登出时间
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        logout_time: 登出时间
    
    Returns:
        是否更新成功
    """
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    
    db_user.last_logout_at = logout_time
    db.commit()
    return True
