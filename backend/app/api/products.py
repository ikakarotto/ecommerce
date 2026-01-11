"""商品相关的API端点

提供商品的查询、创建、更新和删除等功能，包括：
- 获取商品列表（支持分页和分类筛选）
- 获取单个商品详情
- 创建商品（仅管理员）
- 更新商品信息（仅管理员）
- 删除商品（仅管理员）
"""

from typing import Optional
from fastapi import APIRouter, Depends, status, Query, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, get_current_admin_user
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.crud.product import (
    get_product,
    get_products,
    create_product,
    update_product,
    delete_product
)
from app.models.user import User
from app.common.response import success
from app.common.exceptions import ProductNotFoundException

# 创建商品相关的路由器
router = APIRouter(prefix="/products", tags=["商品"])


@router.get("")
def read_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    category_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """获取商品列表
    
    支持分页和按分类筛选
    
    Args:
        skip: 跳过的记录数（分页），默认为0，最小值为0
        limit: 返回的记录数限制，默认为100，最小值为1，最大值为100
        category_id: 分类ID，如果提供则只返回该分类下的商品
        db: 数据库会话
    
    Returns:
        商品列表
    """
    products = get_products(db, skip=skip, limit=limit, category_id=category_id)
    product_responses = [ProductResponse.model_validate(p).model_dump(mode='json') for p in products]
    return JSONResponse(
        content=success(data=product_responses, message="获取商品列表成功")
    )


@router.get("/{product_id}")
def read_product(product_id: int, db: Session = Depends(get_db)):
    """获取单个商品详情
    
    Args:
        product_id: 商品ID
        db: 数据库会话
    
    Returns:
        商品详情信息
    
    Raises:
        ProductNotFoundException: 如果商品不存在
    """
    product = get_product(db, product_id=product_id)
    if not product:
        raise ProductNotFoundException(product_id=product_id)
    
    product_response = ProductResponse.model_validate(product)
    return JSONResponse(
        content=success(data=product_response.model_dump(mode='json'), message="获取商品详情成功")
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product_endpoint(
    product: ProductCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """创建商品（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        product: 商品创建信息（名称、描述、价格、库存、分类等）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        创建成功的商品信息
    """
    new_product = create_product(db=db, product=product)
    product_response = ProductResponse.model_validate(new_product)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success(data=product_response.model_dump(mode='json'), message="创建商品成功")
    )


@router.put("/{product_id}")
def update_product_endpoint(
    product_id: int,
    product_update: ProductUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新商品信息（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        product_id: 要更新的商品ID
        product_update: 商品更新信息（可包含名称、描述、价格、库存、分类等）
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        更新后的商品信息
    
    Raises:
        ProductNotFoundException: 如果商品不存在
    """
    product = update_product(db, product_id=product_id, product_update=product_update)
    if not product:
        raise ProductNotFoundException(product_id=product_id)
    
    product_response = ProductResponse.model_validate(product)
    return JSONResponse(
        content=success(data=product_response.model_dump(mode='json'), message="更新商品信息成功")
    )


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product_endpoint(
    product_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """删除商品（仅管理员）
    
    只有管理员权限的用户才能访问此接口
    
    Args:
        product_id: 要删除的商品ID
        current_user: 当前登录的管理员用户（通过依赖注入验证权限）
        db: 数据库会话
    
    Returns:
        无（HTTP 204 No Content）
    
    Raises:
        ProductNotFoundException: 如果商品不存在
    """
    is_success = delete_product(db, product_id=product_id)
    if not is_success:
        raise ProductNotFoundException(product_id=product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
