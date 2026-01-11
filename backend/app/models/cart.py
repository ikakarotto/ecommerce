"""
购物车数据模型

定义购物车相关的数据库表结构，包括：
- Cart: 购物车表模型
"""

from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Cart(Base):
    """购物车表模型
    
    存储用户的购物车商品信息
    """
    __tablename__ = "cart"
    __table_args__ = {"comment": "购物车表，存储用户购物车中的商品信息"}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="购物车项ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="用户ID")
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, comment="商品ID")
    quantity = Column(Integer, default=1, nullable=False, comment="商品数量")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")

    user = relationship("User", back_populates="cart_items")
    product = relationship("Product")

    def __repr__(self) -> str:
        """购物车对象的字符串表示"""
        return f"<Cart(id={self.id}, user_id={self.user_id}, product_id={self.product_id}, quantity={self.quantity})>"
