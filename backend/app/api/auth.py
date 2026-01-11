"""认证相关的API端点

提供用户注册、登录、用户信息查询和管理等功能，包括：
- 用户注册
- 用户登录（JWT认证）
- 获取当前登录用户信息
- 管理员查询用户列表
- 管理员查询、更新、删除用户
"""

from datetime import timedelta, datetime
from fastapi import APIRouter, Depends, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import create_access_token
from app.core.config import settings
from app.core.deps import get_current_active_user, get_current_admin_user
from app.schemas.user import UserCreate, UserResponse, UserLogin, Token, UserUpdate
from app.crud.user import (
    create_user,
    get_user_by_username,
    get_user_by_email,
    get_users,
    get_user,
    update_user,
    delete_user,
    authenticate_user,
    update_last_login,
    update_last_logout
)
from app.models.user import User
from app.common.response import success
from app.common.exceptions import (
    UserAlreadyExistsException,
    EmailAlreadyExistsException,
    InvalidPasswordException,
    UserNotFoundException,
    UserDisabledException,
    InvalidInviteCodeException
)

# 创建认证相关的路由器
router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """用户注册
    
    创建新用户账号，需要提供用户名、邮箱、密码和有效的邀请码
    
    Args:
        user: 用户注册信息（用户名、邮箱、密码、邀请码）
        db: 数据库会话
    
    Returns:
        创建成功的用户信息（不包含密码）
    
    Raises:
        UserAlreadyExistsException: 如果用户名已被注册
        EmailAlreadyExistsException: 如果邮箱已被注册
        InvalidInviteCodeException: 如果邀请码无效
    """
    # 检查用户名是否已存在
    db_user = get_user_by_username(db, username=user.username)
    if db_user:
        raise UserAlreadyExistsException(username=user.username)
    
    # 检查邮箱是否已被注册
    db_user = get_user_by_email(db, email=user.email)
    if db_user:
        raise EmailAlreadyExistsException(email=user.email)
    
    # 创建新用户（会验证邀请码）
    try:
        new_user = create_user(db=db, user=user)
    except ValueError as e:
        if "无效的邀请码" in str(e):
            raise InvalidInviteCodeException(code=user.invite_code)
        raise
    
    user_response = UserResponse.model_validate(new_user)
    
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success(data=user_response.model_dump(mode='json'), message="注册成功")
    )


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """用户登录
    
    使用用户名或邮箱和密码进行登录验证，成功后返回JWT访问令牌
    
    Args:
        form_data: OAuth2密码请求表单（包含username和password字段，username可以是用户名或邮箱）
        db: 数据库会话
    
    Returns:
        包含访问令牌和令牌类型的响应
    
    Raises:
        InvalidPasswordException: 如果用户名/邮箱或密码错误
        UserDisabledException: 如果用户已被禁用
    """
    # 验证用户名和密码
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise InvalidPasswordException()
    
    # 检查用户是否被禁用
    if not user.is_active:
        raise UserDisabledException(user_id=user.id)
    
    # 更新最后登录时间
    update_last_login(db, user.id, datetime.utcnow())
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    return JSONResponse(
        content=success(
            data={"access_token": access_token, "token_type": "bearer"},
            message="登录成功"
        )
    )


@router.post("/logout")
def logout(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """用户登出
    
    记录用户登出时间
    
    Args:
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        登出成功的响应
    """
    # 更新最后登出时间
    update_last_logout(db, current_user.id, datetime.utcnow())
    
    return JSONResponse(
        content=success(data={}, message="登出成功")
    )


@router.get("/me")
def read_users_me(current_user: User = Depends(get_current_active_user)):
    """获取当前登录用户信息
    
    需要在请求头中携带有效的JWT令牌
    
    Args:
        current_user: 当前登录的用户对象（通过依赖注入获取）
    
    Returns:
        当前用户的信息（不包含密码）
    """
    user_response = UserResponse.model_validate(current_user)
    return JSONResponse(
        content=success(data=user_response.model_dump(mode='json'), message="获取用户信息成功")
    )


@router.get("/users")
def read_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取用户列表（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        skip: 跳过的记录数（分页）
        limit: 返回的记录数限制
        current_user: 当前登录的管理员用户（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        用户列表（不包含密码）
    """
    users = get_users(db, skip=skip, limit=limit)
    user_responses = [UserResponse.model_validate(user).model_dump(mode='json') for user in users]
    return JSONResponse(
        content=success(data=user_responses, message="获取用户列表成功")
    )


@router.get("/users/{user_id}")
def read_user(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取指定用户信息（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        user_id: 要查询的用户ID
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        指定用户的信息（不包含密码）
    
    Raises:
        UserNotFoundException: 如果用户不存在
    """
    user = get_user(db, user_id=user_id)
    if not user:
        raise UserNotFoundException(user_id=user_id)
    
    user_response = UserResponse.model_validate(user)
    return JSONResponse(
        content=success(data=user_response.model_dump(mode='json'), message="获取用户信息成功")
    )


@router.put("/users/{user_id}")
def update_user_endpoint(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新用户信息（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        user_id: 要更新的用户ID
        user_update: 用户更新信息（可包含用户名、邮箱、密码、是否管理员等）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        更新后的用户信息（不包含密码）
    
    Raises:
        UserNotFoundException: 如果用户不存在
    """
    user = update_user(db, user_id=user_id, user_update=user_update)
    if not user:
        raise UserNotFoundException(user_id=user_id)
    
    user_response = UserResponse.model_validate(user)
    return JSONResponse(
        content=success(data=user_response.model_dump(mode='json'), message="更新用户信息成功")
    )


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_endpoint(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """删除用户（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        user_id: 要删除的用户ID
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        无（HTTP 204 No Content）
    
    Raises:
        UserNotFoundException: 如果用户不存在
    """
    is_success = delete_user(db, user_id=user_id)
    if not is_success:
        raise UserNotFoundException(user_id=user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
