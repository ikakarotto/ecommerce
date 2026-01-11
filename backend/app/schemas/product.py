"""
商品相关的 Pydantic 模型

定义商品数据的数据验证和序列化模型，包括：
- 商品创建、更新、查询的请求模型
- 商品响应模型
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProductBase(BaseModel):
    """商品基础模型
    
    包含商品的基本信息字段
    """
    name: str = Field(..., min_length=1, max_length=200, description="商品名称，1-200个字符")
    description: Optional[str] = Field(None, description="商品描述")
    price: float = Field(..., gt=0, description="商品价格，必须大于0")
    stock: int = Field(..., ge=0, description="商品库存，必须大于等于0")
    image_url: Optional[str] = Field(None, description="商品图片URL")
    category_id: Optional[int] = Field(None, description="商品分类ID")


class ProductCreate(ProductBase):
    """商品创建模型
    
    用于创建新商品时的请求验证
    """
    pass


class ProductUpdate(BaseModel):
    """商品更新模型
    
    用于更新商品信息时的请求验证，所有字段都是可选的
    """
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="商品名称")
    description: Optional[str] = Field(None, description="商品描述")
    price: Optional[float] = Field(None, gt=0, description="商品价格")
    stock: Optional[int] = Field(None, ge=0, description="商品库存")
    image_url: Optional[str] = Field(None, description="商品图片URL")
    category_id: Optional[int] = Field(None, description="商品分类ID")
    is_active: Optional[bool] = Field(None, description="是否上架")


class ProductResponse(ProductBase):
    """商品响应模型
    
    用于返回商品信息，包含所有公开字段
    """
    id: int = Field(..., description="商品ID")
    is_active: bool = Field(..., description="是否上架")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True
