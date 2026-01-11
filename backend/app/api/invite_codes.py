"""邀请码相关的API端点

提供邀请码的创建、查询、更新、删除等功能，包括：
- 创建单个邀请码
- 批量创建邀请码
- 查询邀请码列表
- 查询指定邀请码
- 更新邀请码
- 删除邀请码
"""

from typing import Optional
from fastapi import APIRouter, Depends, status, Query, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, get_current_admin_user
from app.schemas.invite_code import (
    InviteCodeCreate,
    InviteCodeUpdate,
    InviteCodeResponse,
    InviteCodeBatchCreate
)
from app.crud.invite_code import (
    create_invite_code,
    create_invite_codes_batch,
    get_invite_code,
    get_invite_codes,
    update_invite_code,
    delete_invite_code
)
from app.models.user import User
from app.models.invite_code import InviteCodeStatus
from app.common.response import success
from app.common.exceptions import InviteCodeNotFoundException

# 创建邀请码相关的路由器
router = APIRouter(prefix="/invite-codes", tags=["邀请码"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_invite_code_endpoint(
    invite_code: InviteCodeCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """创建邀请码（仅管理员）
    
    创建一个新的邀请码，只有管理员权限的用户才能访问此接口
    
    Args:
        invite_code: 邀请码创建信息（包含过期时间）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        创建成功的邀请码信息
    """
    new_invite_code = create_invite_code(
        db=db,
        invite_code=invite_code,
        creator_id=current_user.id
    )
    
    invite_code_response = InviteCodeResponse.model_validate(new_invite_code)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success(data=invite_code_response.model_dump(mode='json'), message="创建邀请码成功")
    )


@router.post("/batch", status_code=status.HTTP_201_CREATED)
def create_invite_codes_batch_endpoint(
    batch_create: InviteCodeBatchCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """批量创建邀请码（仅管理员）
    
    批量创建多个邀请码，只有管理员权限的用户才能访问此接口
    
    Args:
        batch_create: 批量创建信息（包含数量和过期时间）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        创建成功的邀请码列表
    """
    invite_codes = create_invite_codes_batch(
        db=db,
        count=batch_create.count,
        creator_id=current_user.id,
        expires_at=batch_create.expires_at
    )
    
    invite_code_responses = [InviteCodeResponse.model_validate(ic).model_dump(mode='json') for ic in invite_codes]
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success(data=invite_code_responses, message=f"批量创建{len(invite_codes)}个邀请码成功")
    )


@router.get("")
def read_invite_codes(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = Query(None, description="状态筛选（unused/used/expired）"),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取邀请码列表（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        skip: 跳过的记录数（分页）
        limit: 返回的记录数限制
        status: 状态筛选（可选）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        邀请码列表
    """
    invite_codes = get_invite_codes(db, skip=skip, limit=limit, status=status)
    invite_code_responses = [InviteCodeResponse.model_validate(ic).model_dump(mode='json') for ic in invite_codes]
    return JSONResponse(
        content=success(data=invite_code_responses, message="获取邀请码列表成功")
    )


@router.get("/{invite_code_id}")
def read_invite_code(
    invite_code_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取指定邀请码信息（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        invite_code_id: 要查询的邀请码ID
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        指定邀请码的信息
    
    Raises:
        InviteCodeNotFoundException: 如果邀请码不存在
    """
    invite_code = get_invite_code(db, invite_code_id=invite_code_id)
    if not invite_code:
        raise InviteCodeNotFoundException(invite_code_id=invite_code_id)
    
    invite_code_response = InviteCodeResponse.model_validate(invite_code)
    return JSONResponse(
        content=success(data=invite_code_response.model_dump(mode='json'), message="获取邀请码信息成功")
    )


@router.put("/{invite_code_id}")
def update_invite_code_endpoint(
    invite_code_id: int,
    invite_code_update: InviteCodeUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新邀请码信息（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        invite_code_id: 要更新的邀请码ID
        invite_code_update: 邀请码更新信息（可包含状态、过期时间等）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        更新后的邀请码信息
    
    Raises:
        InviteCodeNotFoundException: 如果邀请码不存在
    """
    invite_code = update_invite_code(
        db,
        invite_code_id=invite_code_id,
        invite_code_update=invite_code_update
    )
    if not invite_code:
        raise InviteCodeNotFoundException(invite_code_id=invite_code_id)
    
    invite_code_response = InviteCodeResponse.model_validate(invite_code)
    return JSONResponse(
        content=success(data=invite_code_response.model_dump(mode='json'), message="更新邀请码信息成功")
    )


@router.delete("/{invite_code_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_invite_code_endpoint(
    invite_code_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """删除邀请码（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        invite_code_id: 要删除的邀请码ID
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        无（HTTP 204 No Content）
    
    Raises:
        InviteCodeNotFoundException: 如果邀请码不存在
    """
    is_success = delete_invite_code(db, invite_code_id=invite_code_id)
    if not is_success:
        raise InviteCodeNotFoundException(invite_code_id=invite_code_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
