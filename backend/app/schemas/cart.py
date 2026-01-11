"""
购物车相关的 Pydantic 模型

定义购物车数据的数据验证和序列化模型，包括：
- 购物车创建、更新的请求模型
- 购物车响应模型
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CartBase(BaseModel):
    """购物车基础模型
    
    包含购物车的基本信息字段
    """
    product_id: int = Field(..., description="商品ID")
    quantity: int = Field(default=1, gt=0, description="商品数量，必须大于0，默认为1")


class CartCreate(CartBase):
    """购物车创建模型
    
    用于添加商品到购物车时的请求验证
    """
    pass


class CartUpdate(BaseModel):
    """购物车更新模型
    
    用于更新购物车商品数量时的请求验证
    """
    quantity: int = Field(..., gt=0, description="商品数量，必须大于0")


class CartResponse(CartBase):
    """购物车响应模型
    
    用于返回购物车信息，包含所有公开字段
    """
    id: int = Field(..., description="购物车项ID")
    user_id: int = Field(..., description="用户ID")
    product_name: Optional[str] = Field(None, description="商品名称")
    product_price: Optional[float] = Field(None, description="商品单价")
    image_url: Optional[str] = Field(None, description="商品图片URL")
    subtotal: Optional[float] = Field(None, description="小计金额")
    is_active: Optional[bool] = Field(None, description="商品是否激活")
    stock: Optional[int] = Field(None, description="商品库存")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True
