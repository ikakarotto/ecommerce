"""订单相关的API端点

提供订单的查询、创建、状态更新和取消等功能，包括：
- 获取当前用户的订单列表
- 获取单个订单详情
- 从购物车创建订单
- 更新订单状态（仅管理员）
- 取消订单
"""

from typing import Optional
from fastapi import APIRouter, Depends, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, get_current_admin_user
from app.schemas.order import OrderCreate, OrderUpdate, OrderResponse
from app.crud.order import (
    get_order,
    get_orders,
    create_order_from_cart,
    update_order_status,
    cancel_order
)
from app.models.user import User
from app.models.order import OrderStatus
from app.common.response import success, paginated
from app.common.exceptions import (
    OrderNotFoundException,
    OrderCannotBeCancelledException,
    BusinessException
)

# 创建订单相关的路由器
router = APIRouter(prefix="/orders", tags=["订单"])


@router.get("")
def read_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的订单列表
    
    支持分页查询
    
    Args:
        skip: 跳过的记录数（分页），默认为0，最小值为0
        limit: 返回的记录数限制，默认为100，最小值为1，最大值为100
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        当前用户的订单列表，按创建时间倒序排列
    """
    orders, total = get_orders(db, user_id=current_user.id, skip=skip, limit=limit)
    order_responses = [OrderResponse.model_validate(o).model_dump(mode='json') for o in orders]
    page = skip // limit + 1 if limit > 0 else 1
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=paginated(data=order_responses, total=total, page=page, page_size=limit)
    )


@router.get("/admin/all")
def read_all_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取所有订单列表（仅管理员）
    
    支持分页查询
    
    Args:
        skip: 跳过的记录数（分页），默认为0，最小值为0
        limit: 返回的记录数限制，默认为100，最小值为1，最大值为100
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        所有订单列表，按创建时间倒序排列
    """
    orders, total = get_orders(db, user_id=None, skip=skip, limit=limit)
    order_responses = [OrderResponse.model_validate(o).model_dump(mode='json') for o in orders]
    page = skip // limit + 1 if limit > 0 else 1
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=paginated(data=order_responses, total=total, page=page, page_size=limit)
    )


@router.get("/{order_id}")
def read_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取单个订单详情
    
    用户只能查看自己的订单
    
    Args:
        order_id: 订单ID
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        订单详情信息
    
    Raises:
        OrderNotFoundException: 如果订单不存在
        BusinessException: 如果用户无权访问此订单
    """
    order = get_order(db, order_id=order_id)
    if not order:
        raise OrderNotFoundException(order_id=order_id)
    
    # 验证订单是否属于当前用户
    if order.user_id != current_user.id:
        raise BusinessException(
            code=50002,
            message="无权访问此订单",
            data={"order_id": order_id}
        )
    
    order_response = OrderResponse.model_validate(order)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=success(data=order_response.model_dump(mode='json'))
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """从购物车创建订单
    
    该接口会：
    1. 检查购物车是否为空
    2. 验证商品库存是否充足
    3. 计算订单总金额
    4. 创建订单和订单项
    5. 扣减商品库存
    6. 清空购物车
    
    整个过程在事务中执行，任何错误都会回滚
    
    Args:
        order_data: 订单创建数据（收货地址、联系电话等）
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        创建成功的订单信息
    
    Raises:
        BusinessException: 如果购物车为空或商品库存不足
    """
    order = create_order_from_cart(db, user_id=current_user.id, order_data=order_data)
    if not order:
        raise BusinessException(
            code=30002,
            message="购物车为空，无法创建订单",
            data={"user_id": current_user.id}
        )
    
    order_response = OrderResponse.model_validate(order)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success(data=order_response.model_dump(mode='json'), message="订单创建成功")
    )


@router.put("/{order_id}/status")
def update_order_status_endpoint(
    order_id: int,
    order_update: OrderUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新订单状态（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        order_id: 订单ID
        order_update: 订单更新信息（必须包含订单状态）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        更新后的订单信息
    
    Raises:
        BusinessException: 如果未提供订单状态或订单不存在
    """
    # 验证是否提供了订单状态
    if not order_update.status:
        raise BusinessException(
            code=99003,
            message="必须提供订单状态",
            data={"order_id": order_id}
        )
    
    order = update_order_status(db, order_id=order_id, status=order_update.status)
    if not order:
        raise OrderNotFoundException(order_id=order_id)
    
    order_response = OrderResponse.model_validate(order)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=success(data=order_response.model_dump(mode='json'), message="订单状态更新成功")
    )


@router.post("/{order_id}/cancel")
def cancel_order_endpoint(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """取消订单
    
    该接口会：
    1. 检查订单是否存在
    2. 验证订单状态是否为待支付
    3. 将订单状态改为已取消
    4. 回滚所有订单项的商品库存
    
    只能取消待支付状态的订单
    
    Args:
        order_id: 订单ID
        current_user: 当前登录的用户对象（通过依赖注入获取）
        db: 数据库会话
    
    Returns:
        取消后的订单信息
    
    Raises:
        OrderNotFoundException: 如果订单不存在
        OrderCannotBeCancelledException: 如果订单状态不允许取消
    """
    try:
        order = cancel_order(db, order_id=order_id)
        if not order:
            raise OrderNotFoundException(order_id=order_id)
        
        order_response = OrderResponse.model_validate(order)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=success(data=order_response.model_dump(mode='json'), message="订单取消成功")
        )
    except ValueError as e:
        # 解析错误消息，提取订单状态信息
        error_msg = str(e)
        if "当前状态" in error_msg:
            # 尝试从错误消息中提取当前状态
            parts = error_msg.split("当前状态:")
            if len(parts) > 1:
                current_status = parts[1].strip()
                raise OrderCannotBeCancelledException(order_id=order_id, current_status=current_status)
        raise OrderCannotBeCancelledException(order_id=order_id, current_status="未知")
