"""
邀请码相关的 Pydantic 模型

定义邀请码数据的数据验证和序列化模型，包括：
- 邀请码创建、更新的请求模型
- 邀请码响应模型
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.invite_code import InviteCodeStatus


class InviteCodeBase(BaseModel):
    """邀请码基础模型
    
    包含邀请码的基本信息字段
    """
    expires_at: Optional[datetime] = Field(None, description="过期时间")


class InviteCodeCreate(InviteCodeBase):
    """邀请码创建模型
    
    用于创建新邀请码时的请求验证
    """
    pass


class InviteCodeUpdate(BaseModel):
    """邀请码更新模型
    
    用于更新邀请码信息时的请求验证，所有字段都是可选的
    """
    status: Optional[InviteCodeStatus] = Field(None, description="邀请码状态")
    expires_at: Optional[datetime] = Field(None, description="过期时间")


class InviteCodeResponse(BaseModel):
    """邀请码响应模型
    
    用于返回邀请码信息，包含所有公开字段
    """
    id: int = Field(..., description="邀请码ID")
    code: str = Field(..., description="邀请码")
    status: InviteCodeStatus = Field(..., description="邀请码状态")
    creator_id: Optional[int] = Field(None, description="创建者ID")
    used_by_id: Optional[int] = Field(None, description="使用者ID")
    expires_at: Optional[datetime] = Field(None, description="过期时间")
    used_at: Optional[datetime] = Field(None, description="使用时间")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True


class InviteCodeBatchCreate(BaseModel):
    """批量创建邀请码模型
    
    用于批量创建邀请码时的请求验证
    """
    count: int = Field(..., ge=1, le=100, description="创建数量，1-100个")
    expires_at: Optional[datetime] = Field(None, description="过期时间")
