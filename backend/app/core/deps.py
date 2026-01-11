"""依赖注入函数

提供FastAPI依赖注入函数，用于认证和授权，包括：
- OAuth2密码认证方案
- 获取当前登录用户
- 验证用户是否激活
- 验证用户是否为管理员
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError
from app.core.database import get_db
from app.core.security import decode_access_token
from app.crud.user import get_user
from app.models.user import User

# 创建OAuth2密码认证方案
# tokenUrl指定获取令牌的端点
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """获取当前登录用户
    
    该函数通过JWT令牌验证用户身份，并返回用户对象
    
    使用方式：
        @router.get("/users/me")
        def read_users_me(current_user: User = Depends(get_current_user)):
            return current_user
    
    Args:
        token: JWT访问令牌（通过OAuth2PasswordBearer自动从请求头中提取）
        db: 数据库会话（通过依赖注入获取）
    
    Returns:
        当前登录的用户对象
    
    Raises:
        HTTPException: 如果令牌无效、过期或用户不存在
    """
    # 定义凭据异常，在验证失败时抛出
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # 解码JWT令牌
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    # 从令牌中提取用户ID
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    # 从数据库中获取用户信息
    user = get_user(db, user_id=int(user_id))
    if user is None:
        raise credentials_exception
    
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """获取当前激活的用户
    
    该函数在get_current_user的基础上，额外验证用户是否被激活
    
    使用方式：
        @router.get("/users/me")
        def read_users_me(current_user: User = Depends(get_current_active_user)):
            return current_user
    
    Args:
        current_user: 当前登录的用户对象（通过get_current_user获取）
    
    Returns:
        当前激活的用户对象
    
    Raises:
        HTTPException: 如果用户已被禁用
    """
    # 检查用户是否被激活
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用"
        )
    return current_user


def get_current_admin_user(current_user: User = Depends(get_current_active_user)) -> User:
    """获取当前管理员用户
    
    该函数在get_current_active_user的基础上，额外验证用户是否为管理员
    
    使用方式：
        @router.get("/admin/users")
        def read_users(current_user: User = Depends(get_current_admin_user)):
            # 只有管理员才能访问此接口
            pass
    
    Args:
        current_user: 当前激活的用户对象（通过get_current_active_user获取）
    
    Returns:
        当前管理员用户对象
    
    Raises:
        HTTPException: 如果用户不是管理员
    """
    # 检查用户是否为管理员
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    return current_user
