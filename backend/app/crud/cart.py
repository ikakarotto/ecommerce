"""
购物车相关的 CRUD 操作

提供购物车数据的创建、读取、更新、删除操作，包括：
- 购物车项查询（按ID、用户ID、用户+商品）
- 购物车列表查询
- 购物车项创建、更新、删除
- 清空购物车
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.cart import Cart
from app.schemas.cart import CartCreate, CartUpdate


def get_cart_item(db: Session, cart_id: int) -> Optional[Cart]:
    """根据购物车项ID获取购物车项
    
    Args:
        db: 数据库会话
        cart_id: 购物车项ID
    
    Returns:
        购物车项对象，如果不存在则返回 None
    """
    return db.query(Cart).filter(Cart.id == cart_id).first()


def get_cart_items(db: Session, user_id: int) -> List[Cart]:
    """获取用户的所有购物车项
    
    Args:
        db: 数据库会话
        user_id: 用户ID
    
    Returns:
        购物车项列表
    """
    return db.query(Cart).filter(Cart.user_id == user_id).all()


def get_cart_item_by_user_product(db: Session, user_id: int, product_id: int) -> Optional[Cart]:
    """根据用户ID和商品ID获取购物车项
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        product_id: 商品ID
    
    Returns:
        购物车项对象，如果不存在则返回 None
    """
    return db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.product_id == product_id
    ).first()


def create_cart_item(db: Session, cart_item: CartCreate, user_id: int) -> Cart:
    """创建购物车项
    
    Args:
        db: 数据库会话
        cart_item: 购物车项创建数据
        user_id: 用户ID
    
    Returns:
        创建的购物车项对象
    """
    db_cart_item = Cart(user_id=user_id, **cart_item.model_dump())
    db.add(db_cart_item)
    db.commit()
    db.refresh(db_cart_item)
    return db_cart_item


def update_cart_item(db: Session, cart_id: int, cart_update: CartUpdate) -> Optional[Cart]:
    """更新购物车项
    
    Args:
        db: 数据库会话
        cart_id: 购物车项ID
        cart_update: 购物车项更新数据
    
    Returns:
        更新后的购物车项对象，如果购物车项不存在则返回 None
    """
    db_cart_item = get_cart_item(db, cart_id)
    if not db_cart_item:
        return None
    
    db_cart_item.quantity = cart_update.quantity
    db.commit()
    db.refresh(db_cart_item)
    return db_cart_item


def delete_cart_item(db: Session, cart_id: int) -> bool:
    """删除购物车项
    
    Args:
        db: 数据库会话
        cart_id: 购物车项ID
    
    Returns:
        是否删除成功
    """
    db_cart_item = get_cart_item(db, cart_id)
    if not db_cart_item:
        return False
    
    db.delete(db_cart_item)
    db.commit()
    return True


def clear_cart(db: Session, user_id: int) -> bool:
    """清空用户的购物车
    
    Args:
        db: 数据库会话
        user_id: 用户ID
    
    Returns:
        是否清空成功
    """
    db.query(Cart).filter(Cart.user_id == user_id).delete()
    db.commit()
    return True
