"""
商品分类数据模型

定义商品分类相关的数据库表结构，包括：
- Category: 商品分类表模型
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Category(Base):
    """商品分类表模型
    
    存储商品分类的基本信息
    """
    __tablename__ = "categories"
    __table_args__ = {"comment": "商品分类表，存储商品分类的基本信息"}

    id = Column(Integer, primary_key=True, index=True, comment="分类ID")
    name = Column(String(100), unique=True, nullable=False, index=True, comment="分类名称")
    description = Column(Text, nullable=True, comment="分类描述")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否激活")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")

    products = relationship("Product", back_populates="category")

    def __repr__(self):
        """分类对象的字符串表示"""
        return f"<Category(id={self.id}, name='{self.name}')>"
