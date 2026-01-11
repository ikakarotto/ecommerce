"""
用户相关的 Pydantic 模型

定义用户数据的数据验证和序列化模型，包括：
- 用户创建、更新、登录的请求模型
- 用户响应模型
- JWT 令牌模型
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.models.user import UserRole


class UserBase(BaseModel):
    """用户基础模型
    
    包含用户的基本信息字段
    """
    username: str = Field(..., min_length=3, max_length=50, description="用户名，3-50个字符")
    email: EmailStr = Field(..., description="邮箱地址")


class UserCreate(UserBase):
    """用户创建模型
    
    用于注册新用户时的请求验证
    """
    password: str = Field(..., min_length=6, max_length=100, description="密码，6-100个字符")
    invite_code: str = Field(..., min_length=1, max_length=32, description="邀请码")


class UserUpdate(BaseModel):
    """用户更新模型
    
    用于更新用户信息时的请求验证，所有字段都是可选的
    """
    email: Optional[EmailStr] = Field(None, description="邮箱地址")
    role: Optional[UserRole] = Field(None, description="用户角色")
    is_active: Optional[bool] = Field(None, description="是否激活")


class UserLogin(BaseModel):
    """用户登录模型
    
    用于用户登录时的请求验证
    """
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserResponse(UserBase):
    """用户响应模型
    
    用于返回用户信息，包含所有公开字段
    """
    id: int = Field(..., description="用户ID")
    role: UserRole = Field(..., description="用户角色")
    is_active: bool = Field(..., description="是否激活")
    last_login_at: Optional[datetime] = Field(None, description="最后登录时间")
    last_logout_at: Optional[datetime] = Field(None, description="最后登出时间")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT 令牌模型
    
    用于返回登录成功后的访问令牌
    """
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
