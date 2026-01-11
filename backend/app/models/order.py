"""
订单数据模型

定义订单相关的数据库表结构，包括：
- OrderStatus: 订单状态枚举
- Order: 订单表模型
- OrderItem: 订单项表模型
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class OrderStatus(str, enum.Enum):
    """订单状态枚举
    
    定义订单的状态流转
    """
    PENDING = "pending"  # 待支付
    PAID = "paid"  # 已支付
    SHIPPED = "shipped"  # 已发货
    DELIVERED = "delivered"  # 已送达
    CANCELLED = "cancelled"  # 已取消


class Order(Base):
    """订单表模型
    
    存储订单的基本信息和状态
    """
    __tablename__ = "orders"
    __table_args__ = {"comment": "订单表，存储订单基本信息、状态和收货信息"}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="订单ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="用户ID")
    total_amount = Column(Float, nullable=False, comment="订单总金额")
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING, nullable=False, comment="订单状态")
    shipping_address = Column(String(500), nullable=False, comment="收货地址")
    contact_phone = Column(String(20), nullable=False, comment="联系电话")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")

    user = relationship("User", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        """订单对象的字符串表示"""
        return f"<Order(id={self.id}, user_id={self.user_id}, total_amount={self.total_amount}, status='{self.status}')>"


class OrderItem(Base):
    """订单项表模型
    
    存储订单中的商品明细信息
    """
    __tablename__ = "order_items"
    __table_args__ = {"comment": "订单项表，存储订单中的商品明细信息（快照）"}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="订单项ID")
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, comment="订单ID")
    product_id = Column(Integer, ForeignKey("products.id", ondelete="SET NULL"), nullable=True, comment="商品ID")
    product_name = Column(String(200), nullable=False, comment="商品名称（快照）")
    quantity = Column(Integer, nullable=False, comment="商品数量")
    unit_price = Column(Float, nullable=False, comment="商品单价（快照）")
    subtotal = Column(Float, nullable=False, comment="小计金额")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

    order = relationship("Order", back_populates="order_items")
    product = relationship("Product")

    def __repr__(self) -> str:
        """订单项对象的字符串表示"""
        return f"<OrderItem(id={self.id}, order_id={self.order_id}, product_name='{self.product_name}', quantity={self.quantity})>"
