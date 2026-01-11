"""
邀请码相关的 CRUD 操作

提供邀请码数据的创建、读取、更新、删除操作，包括：
- 邀请码查询（按ID、邀请码）
- 邀请码列表查询
- 邀请码创建、更新、删除
- 邀请码验证和使用
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.invite_code import InviteCode, InviteCodeStatus
from app.schemas.invite_code import InviteCodeCreate, InviteCodeUpdate
import secrets
import string


def get_invite_code(db: Session, invite_code_id: int) -> Optional[InviteCode]:
    """根据邀请码ID获取邀请码
    
    Args:
        db: 数据库会话
        invite_code_id: 邀请码ID
    
    Returns:
        邀请码对象，如果不存在则返回 None
    """
    return db.query(InviteCode).filter(InviteCode.id == invite_code_id).first()


def get_invite_code_by_code(db: Session, code: str) -> Optional[InviteCode]:
    """根据邀请码字符串获取邀请码
    
    Args:
        db: 数据库会话
        code: 邀请码字符串
    
    Returns:
        邀请码对象，如果不存在则返回 None
    """
    return db.query(InviteCode).filter(InviteCode.code == code).first()


def get_invite_codes(db: Session, skip: int = 0, limit: int = 100, status: Optional[str] = None) -> List[InviteCode]:
    """获取邀请码列表
    
    Args:
        db: 数据库会话
        skip: 跳过的记录数（分页）
        limit: 返回的记录数限制
        status: 状态筛选（可选）
    
    Returns:
        邀请码列表
    """
    query = db.query(InviteCode)
    if status:
        query = query.filter(InviteCode.status == status)
    return query.offset(skip).limit(limit).all()


def generate_invite_code() -> str:
    """生成随机邀请码
    
    生成一个32位的随机字符串作为邀请码
    
    Returns:
        邀请码字符串
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(32))


def create_invite_code(db: Session, invite_code: InviteCodeCreate, creator_id: int) -> InviteCode:
    """创建新邀请码
    
    Args:
        db: 数据库会话
        invite_code: 邀请码创建数据
        creator_id: 创建者ID（管理员）
    
    Returns:
        创建的邀请码对象
    """
    code = generate_invite_code()
    db_invite_code = InviteCode(
        code=code,
        creator_id=creator_id,
        expires_at=invite_code.expires_at
    )
    db.add(db_invite_code)
    db.commit()
    db.refresh(db_invite_code)
    return db_invite_code


def update_invite_code(db: Session, invite_code_id: int, invite_code_update: InviteCodeUpdate) -> Optional[InviteCode]:
    """更新邀请码信息
    
    Args:
        db: 数据库会话
        invite_code_id: 邀请码ID
        invite_code_update: 邀请码更新数据
    
    Returns:
        更新后的邀请码对象，如果邀请码不存在则返回 None
    """
    db_invite_code = get_invite_code(db, invite_code_id)
    if not db_invite_code:
        return None
    
    update_data = invite_code_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_invite_code, field, value)
    
    db.commit()
    db.refresh(db_invite_code)
    return db_invite_code


def delete_invite_code(db: Session, invite_code_id: int) -> bool:
    """删除邀请码
    
    Args:
        db: 数据库会话
        invite_code_id: 邀请码ID
    
    Returns:
        是否删除成功
    """
    db_invite_code = get_invite_code(db, invite_code_id)
    if not db_invite_code:
        return False
    
    db.delete(db_invite_code)
    db.commit()
    return True


def validate_invite_code(db: Session, code: str) -> bool:
    """验证邀请码是否有效
    
    验证邀请码是否存在、未使用、未过期
    
    Args:
        db: 数据库会话
        code: 邀请码字符串
    
    Returns:
        邀请码是否有效
    """
    invite_code = get_invite_code_by_code(db, code)
    if not invite_code:
        return False
    
    if invite_code.status != InviteCodeStatus.UNUSED:
        return False
    
    if invite_code.expires_at and invite_code.expires_at < datetime.now():
        return False
    
    return True


def use_invite_code(db: Session, code: str, user_id: int) -> Optional[InviteCode]:
    """使用邀请码
    
    标记邀请码为已使用，并记录使用者和使用时间
    
    Args:
        db: 数据库会话
        code: 邀请码字符串
        user_id: 使用者ID
    
    Returns:
        更新后的邀请码对象，如果邀请码无效则返回 None
    """
    invite_code = get_invite_code_by_code(db, code)
    if not invite_code:
        return None
    
    if invite_code.status != InviteCodeStatus.UNUSED:
        return None
    
    if invite_code.expires_at and invite_code.expires_at < datetime.now():
        return False
    
    invite_code.status = InviteCodeStatus.USED
    invite_code.used_by_id = user_id
    invite_code.used_at = datetime.now()
    
    db.commit()
    db.refresh(invite_code)
    return invite_code


def create_invite_codes_batch(db: Session, count: int, creator_id: int, expires_at: Optional[datetime] = None) -> List[InviteCode]:
    """批量创建邀请码
    
    Args:
        db: 数据库会话
        count: 创建数量
        creator_id: 创建者ID（管理员）
        expires_at: 过期时间（可选）
    
    Returns:
        创建的邀请码对象列表
    """
    invite_codes = []
    for _ in range(count):
        code = generate_invite_code()
        db_invite_code = InviteCode(
            code=code,
            creator_id=creator_id,
            expires_at=expires_at
        )
        db.add(db_invite_code)
        invite_codes.append(db_invite_code)
    
    db.commit()
    for invite_code in invite_codes:
        db.refresh(invite_code)
    
    return invite_codes
