"""
商品相关的 CRUD 操作

提供商品数据的创建、读取、更新、删除操作，包括：
- 商品查询（按ID、分类）
- 商品列表查询
- 商品创建、更新、删除
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


def get_product(db: Session, product_id: int) -> Optional[Product]:
    """根据商品ID获取商品
    
    Args:
        db: 数据库会话
        product_id: 商品ID
    
    Returns:
        商品对象，如果不存在则返回 None
    """
    return db.query(Product).filter(Product.id == product_id).first()


def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category_id: Optional[int] = None
) -> List[Product]:
    """获取商品列表
    
    Args:
        db: 数据库会话
        skip: 跳过的记录数（分页）
        limit: 返回的记录数限制
        category_id: 分类ID，如果提供则只返回该分类下的商品
    
    Returns:
        商品列表
    """
    query = db.query(Product)
    if category_id:
        query = query.filter(Product.category_id == category_id)
    return query.offset(skip).limit(limit).all()


def create_product(db: Session, product: ProductCreate) -> Product:
    """创建新商品
    
    Args:
        db: 数据库会话
        product: 商品创建数据
    
    Returns:
        创建的商品对象
    """
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def update_product(db: Session, product_id: int, product_update: ProductUpdate) -> Optional[Product]:
    """更新商品信息
    
    Args:
        db: 数据库会话
        product_id: 商品ID
        product_update: 商品更新数据
    
    Returns:
        更新后的商品对象，如果商品不存在则返回 None
    """
    db_product = get_product(db, product_id)
    if not db_product:
        return None
    
    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product


def delete_product(db: Session, product_id: int) -> bool:
    """删除商品
    
    Args:
        db: 数据库会话
        product_id: 商品ID
    
    Returns:
        是否删除成功
    """
    db_product = get_product(db, product_id)
    if not db_product:
        return False
    
    db.delete(db_product)
    db.commit()
    return True
