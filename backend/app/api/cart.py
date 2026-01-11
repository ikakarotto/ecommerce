"""购物车相关的API端点

提供购物车的查询、添加、更新和删除等功能，包括：
- 获取当前用户的购物车
- 添加商品到购物车（如果商品已存在则增加数量）
- 更新购物车项的数量
- 删除购物车项
- 清空购物车
"""

from fastapi import APIRouter, Depends, status, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user
from app.schemas.cart import CartCreate, CartUpdate, CartResponse
from app.crud.cart import (
    get_cart_items,
    get_cart_item_by_user_product,
    create_cart_item,
    update_cart_item,
    delete_cart_item,
    clear_cart
)
from app.crud.product import get_product
from app.models.user import User
from app.common.response import success
from app.common.exceptions import CartItemNotFoundException, ProductInactiveException

# 创建购物车相关的路由器
router = APIRouter(prefix="/cart", tags=["购物车"])


@router.get("")
def read_cart(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的购物车
    
    需要在请求头中携带有效的JWT令牌
    
    Args:
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        当前用户的购物车项列表
    """
    cart_items = get_cart_items(db, user_id=current_user.id)
    cart_responses = []
    for item in cart_items:
        cart_response = {
            "id": item.id,
            "user_id": item.user_id,
            "product_id": item.product_id,
            "quantity": item.quantity,
            "product_name": item.product.name,
            "product_price": item.product.price,
            "image_url": item.product.image_url,
            "subtotal": item.product.price * item.quantity,
            "is_active": item.product.is_active,
            "stock": item.product.stock,
            "created_at": item.created_at,
            "updated_at": item.updated_at
        }
        cart_responses.append(cart_response)
    
    cart_responses_serialized = [CartResponse.model_validate(r).model_dump(mode='json') for r in cart_responses]
    
    return JSONResponse(
        content=success(data=cart_responses_serialized, message="获取购物车成功")
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def add_to_cart(
    cart_item: CartCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """添加商品到购物车
    
    如果商品已在购物车中，则增加数量；否则创建新的购物车项
    
    Args:
        cart_item: 购物车项创建信息（商品ID和数量）
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        创建或更新后的购物车项
    """
    # 检查商品是否存在
    product = get_product(db, cart_item.product_id)
    if not product:
        raise ProductNotFoundException(product_id=cart_item.product_id)
    
    # 检查商品是否已下架
    if not product.is_active:
        raise ProductInactiveException(product_id=cart_item.product_id)
    
    # 检查商品是否已在购物车中
    existing_item = get_cart_item_by_user_product(
        db, user_id=current_user.id, product_id=cart_item.product_id
    )
    
    # 如果商品已存在，则增加数量
    if existing_item:
        existing_item.quantity += cart_item.quantity
        db.commit()
        db.refresh(existing_item)
        
        cart_response = CartResponse(
            id=existing_item.id,
            user_id=existing_item.user_id,
            product_id=existing_item.product_id,
            quantity=existing_item.quantity,
            product_name=existing_item.product.name,
            product_price=existing_item.product.price,
            image_url=existing_item.product.image_url,
            subtotal=existing_item.product.price * existing_item.quantity,
            created_at=existing_item.created_at,
            updated_at=existing_item.updated_at
        )
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content=success(data=cart_response.model_dump(mode='json'), message="添加商品到购物车成功")
        )
    
    # 如果商品不存在，则创建新的购物车项
    new_item = create_cart_item(db=db, cart_item=cart_item, user_id=current_user.id)
    db.refresh(new_item)
    
    cart_response = CartResponse(
        id=new_item.id,
        user_id=new_item.user_id,
        product_id=new_item.product_id,
        quantity=new_item.quantity,
        product_name=new_item.product.name,
        product_price=new_item.product.price,
        image_url=new_item.product.image_url,
        subtotal=new_item.product.price * new_item.quantity,
        created_at=new_item.created_at,
        updated_at=new_item.updated_at
    )
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success(data=cart_response.model_dump(mode='json'), message="添加商品到购物车成功")
    )


@router.put("/{cart_id}")
def update_cart_item_endpoint(
    cart_id: int,
    cart_update: CartUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """更新购物车项的数量
    
    Args:
        cart_id: 购物车项ID
        cart_update: 购物车项更新信息（数量）
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        更新后的购物车项
    
    Raises:
        CartItemNotFoundException: 如果购物车项不存在
    """
    cart_item = update_cart_item(db, cart_id=cart_id, cart_update=cart_update)
    if not cart_item:
        raise CartItemNotFoundException(cart_item_id=cart_id)
    
    cart_response = CartResponse(
        id=cart_item.id,
        user_id=cart_item.user_id,
        product_id=cart_item.product_id,
        quantity=cart_item.quantity,
        product_name=cart_item.product.name,
        product_price=cart_item.product.price,
        image_url=cart_item.product.image_url,
        subtotal=cart_item.product.price * cart_item.quantity,
        created_at=cart_item.created_at,
        updated_at=cart_item.updated_at
    )
    return JSONResponse(
        content=success(data=cart_response.model_dump(mode='json'), message="更新购物车项成功")
    )


@router.delete("/{cart_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart_item_endpoint(
    cart_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """删除购物车项
    
    Args:
        cart_id: 购物车项ID
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        无（HTTP 204 No Content）
    
    Raises:
        CartItemNotFoundException: 如果购物车项不存在
    """
    is_success = delete_cart_item(db, cart_id=cart_id)
    if not is_success:
        raise CartItemNotFoundException(cart_item_id=cart_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart_endpoint(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """清空购物车
    
    删除当前用户的所有购物车项
    
    Args:
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        无（HTTP 204 No Content）
    """
    clear_cart(db, user_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
