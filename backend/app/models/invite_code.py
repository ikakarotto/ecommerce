"""
邀请码数据模型

定义邀请码相关的数据库表结构，包括：
- InviteCodeStatus: 邀请码状态枚举
- InviteCode: 邀请码表模型
"""

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class InviteCodeStatus(str, enum.Enum):
    """邀请码状态枚举
    
    定义邀请码的使用状态
    """
    UNUSED = "unused"  # 未使用
    USED = "used"  # 已使用
    EXPIRED = "expired"  # 已过期


class InviteCode(Base):
    """邀请码表模型
    
    存储邀请码的基本信息和使用状态
    """
    __tablename__ = "invite_codes"
    __table_args__ = {"comment": "邀请码表，存储邀请码基本信息和使用状态"}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="邀请码ID")
    code = Column(String(32), unique=True, index=True, nullable=False, comment="邀请码")
    status = Column(Enum(InviteCodeStatus), default=InviteCodeStatus.UNUSED, nullable=False, comment="邀请码状态")
    creator_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, comment="创建者ID（管理员）")
    used_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, comment="使用者ID")
    expires_at = Column(DateTime(timezone=True), nullable=True, comment="过期时间")
    used_at = Column(DateTime(timezone=True), nullable=True, comment="使用时间")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")

    creator = relationship("User", foreign_keys=[creator_id], backref="created_invite_codes")
    used_by = relationship("User", foreign_keys=[used_by_id], backref="used_invite_code")

    def __repr__(self) -> str:
        """邀请码对象的字符串表示"""
        return f"<InviteCode(id={self.id}, code='{self.code}', status='{self.status}')>"
