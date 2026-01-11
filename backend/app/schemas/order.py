"""
订单相关的 Pydantic 模型

定义订单数据的数据验证和序列化模型，包括：
- 订单创建、更新的请求模型
- 订单响应模型
- 订单项响应模型
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.order import OrderStatus


class OrderItemBase(BaseModel):
    """订单项基础模型
    
    包含订单项的基本信息字段
    """
    product_id: int = Field(..., description="商品ID")
    product_name: str = Field(..., description="商品名称")
    quantity: int = Field(..., description="商品数量")
    unit_price: float = Field(..., description="商品单价")
    subtotal: float = Field(..., description="小计金额")


class OrderItemResponse(OrderItemBase):
    """订单项响应模型
    
    用于返回订单项信息，包含所有公开字段
    """
    id: int = Field(..., description="订单项ID")
    order_id: int = Field(..., description="订单ID")
    created_at: datetime = Field(..., description="创建时间")

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    """订单基础模型
    
    包含订单的基本信息字段
    """
    shipping_address: str = Field(..., min_length=1, max_length=500, description="收货地址，1-500个字符")
    contact_phone: str = Field(..., min_length=1, max_length=20, description="联系电话，1-20个字符")


class OrderCreate(OrderBase):
    """订单创建模型
    
    用于创建新订单时的请求验证
    """
    cart_item_ids: Optional[List[int]] = Field(None, description="购物车项ID列表，如果提供则只结算指定的商品")


class OrderUpdate(BaseModel):
    """订单更新模型
    
    用于更新订单状态时的请求验证
    """
    status: Optional[OrderStatus] = Field(None, description="订单状态")


class UserInOrder(BaseModel):
    """订单中的用户信息（简化版）
    
    用于在订单响应中包含用户的基本信息
    """
    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")

    class Config:
        from_attributes = True


class OrderResponse(OrderBase):
    """订单响应模型
    
    用于返回订单信息，包含所有公开字段
    """
    id: int = Field(..., description="订单ID")
    user_id: int = Field(..., description="用户ID")
    user: Optional[UserInOrder] = Field(None, description="用户信息")
    total_amount: float = Field(..., description="订单总金额")
    status: OrderStatus = Field(..., description="订单状态")
    order_items: List[OrderItemResponse] = Field(default_factory=list, description="订单项列表")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True
