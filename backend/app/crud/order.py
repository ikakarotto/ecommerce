"""订单相关的CRUD操作

提供订单的创建、查询、更新和取消等功能，包括：
- 从购物车创建订单
- 订单状态管理
- 订单取消和库存回滚
- 订单列表查询
"""

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from app.models.order import Order, OrderItem
from app.models.cart import Cart
from app.schemas.order import OrderCreate, OrderUpdate
from app.models.order import OrderStatus


def get_order(db: Session, order_id: int) -> Optional[Order]:
    """根据订单ID获取订单
    
    Args:
        db: 数据库会话
        order_id: 订单ID
    
    Returns:
        订单对象，如果不存在则返回 None
    """
    return db.query(Order).options(joinedload(Order.user), joinedload(Order.order_items)).filter(Order.id == order_id).first()


def get_orders(
    db: Session,
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100
) -> tuple[List[Order], int]:
    """获取订单列表
    
    Args:
        db: 数据库会话
        user_id: 用户ID，如果提供则只返回该用户的订单
        skip: 跳过的记录数（分页）
        limit: 返回的记录数限制
    
    Returns:
        订单列表，按创建时间倒序排列；总数
    """
    query = db.query(Order).options(joinedload(Order.user), joinedload(Order.order_items))
    if user_id:
        query = query.filter(Order.user_id == user_id)
    
    total = query.count()
    orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    
    return orders, total


def create_order_from_cart(
    db: Session,
    user_id: int,
    order_data: OrderCreate
) -> Optional[Order]:
    """从购物车创建订单
    
    该函数会：
    1. 检查购物车是否为空
    2. 验证商品库存是否充足
    3. 计算订单总金额
    4. 创建订单和订单项
    5. 扣减商品库存
    6. 清空购物车（或只删除已结算的商品）
    
    整个过程在事务中执行，任何错误都会回滚
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        order_data: 订单创建数据（收货地址、联系电话、购物车项ID列表）
    
    Returns:
        创建的订单对象，如果购物车为空则返回 None
    
    Raises:
        ValueError: 如果商品库存不足
        Exception: 其他数据库操作错误
    """
    # 获取用户购物车中的商品
    query = db.query(Cart).filter(Cart.user_id == user_id)
    
    # 如果提供了购物车项ID列表，则只结算指定的商品
    if order_data.cart_item_ids:
        query = query.filter(Cart.id.in_(order_data.cart_item_ids))
    
    cart_items = query.all()
    
    # 如果购物车为空，无法创建订单
    if not cart_items:
        return None
    
    try:
        total_amount = 0.0
        order_items = []
        cart_item_ids_to_delete = []
        
        # 遍历购物车中的每个商品
        for cart_item in cart_items:
            product = cart_item.product
            # 检查商品库存是否充足
            if product.stock < cart_item.quantity:
                raise ValueError(f"商品 {product.name} 库存不足")
            
            # 计算该商品的小计金额
            subtotal = product.price * cart_item.quantity
            total_amount += subtotal
            
            # 创建订单项
            order_item = OrderItem(
                product_id=product.id,
                product_name=product.name,
                quantity=cart_item.quantity,
                unit_price=product.price,
                subtotal=subtotal
            )
            order_items.append(order_item)
            
            # 扣减商品库存
            product.stock -= cart_item.quantity
            
            # 记录需要删除的购物车项ID
            cart_item_ids_to_delete.append(cart_item.id)
        
        # 创建订单主记录
        db_order = Order(
            user_id=user_id,
            total_amount=total_amount,
            status=OrderStatus.PENDING,
            shipping_address=order_data.shipping_address,
            contact_phone=order_data.contact_phone
        )
        
        # 添加订单到数据库并刷新以获取订单ID
        db.add(db_order)
        db.flush()
        
        # 将订单项关联到订单
        for order_item in order_items:
            order_item.order_id = db_order.id
            db.add(order_item)
        
        # 删除已结算的购物车项
        db.query(Cart).filter(Cart.id.in_(cart_item_ids_to_delete)).delete()
        
        # 提交事务
        db.commit()
        db.refresh(db_order)
        return db_order
        
    except Exception as e:
        # 发生任何错误都回滚事务
        db.rollback()
        raise e


def update_order_status(
    db: Session,
    order_id: int,
    status: OrderStatus
) -> Optional[Order]:
    """更新订单状态
    
    Args:
        db: 数据库会话
        order_id: 订单ID
        status: 新的订单状态
    
    Returns:
        更新后的订单对象，如果订单不存在则返回 None
    """
    db_order = get_order(db, order_id)
    if not db_order:
        return None
    
    db_order.status = status
    db.commit()
    db.refresh(db_order)
    return db_order


def cancel_order(db: Session, order_id: int) -> Optional[Order]:
    """取消订单并回滚库存
    
    该函数会：
    1. 检查订单是否存在
    2. 验证订单状态是否为待支付
    3. 将订单状态改为已取消
    4. 回滚所有订单项的商品库存
    
    Args:
        db: 数据库会话
        order_id: 订单ID
    
    Returns:
        取消后的订单对象，如果订单不存在则返回 None
    
    Raises:
        ValueError: 如果订单状态不是待支付
    """
    db_order = get_order(db, order_id)
    if not db_order:
        return None
    
    # 只能取消待支付的订单
    if db_order.status != OrderStatus.PENDING:
        raise ValueError("只能取消待支付订单")
    
    # 回滚每个订单项的商品库存
    for order_item in db_order.order_items:
        product = order_item.product
        product.stock += order_item.quantity
    
    # 更新订单状态为已取消
    db_order.status = OrderStatus.CANCELLED
    db.commit()
    db.refresh(db_order)
    return db_order
