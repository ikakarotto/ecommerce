"""
商品数据模型

定义商品相关的数据库表结构，包括：
- Product: 商品表模型
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Product(Base):
    """商品表模型
    
    存储商品的基本信息和库存信息
    """
    __tablename__ = "products"
    __table_args__ = {"comment": "商品表，存储商品基本信息、价格和库存信息"}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="商品ID")
    name = Column(String(200), nullable=False, index=True, comment="商品名称")
    description = Column(Text, nullable=True, comment="商品描述")
    price = Column(Float, nullable=False, comment="商品价格")
    stock = Column(Integer, default=0, nullable=False, comment="库存数量")
    image_url = Column(String(500), nullable=True, comment="商品图片URL")
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, comment="商品分类ID")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否上架")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")

    category = relationship("Category", back_populates="products")

    def __repr__(self) -> str:
        """商品对象的字符串表示"""
        return f"<Product(id={self.id}, name='{self.name}', price={self.price}, stock={self.stock})>"
