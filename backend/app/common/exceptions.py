"""自定义异常和错误码定义

定义业务异常类、错误码常量和全局异常处理器，包括：
- 业务错误码定义
- 自定义异常类
- 全局异常处理器
"""

from typing import Any, Optional
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from app.common.response import error


# ==================== 错误码定义 ====================

class ErrorCode:
    """错误码常量类
    
    定义所有业务错误码，按照模块分类：
    - 10xxx: 用户相关错误
    - 20xxx: 商品相关错误
    - 30xxx: 购物车相关错误
    - 40xxx: 订单相关错误
    - 50xxx: 认证授权相关错误
    - 99xxx: 系统通用错误
    """
    
    # 用户相关错误 (10xxx)
    USER_NOT_FOUND = 10001
    USER_ALREADY_EXISTS = 10002
    EMAIL_ALREADY_EXISTS = 10003
    USER_DISABLED = 10004
    INVALID_PASSWORD = 10005
    
    # 商品相关错误 (20xxx)
    PRODUCT_NOT_FOUND = 20001
    PRODUCT_ALREADY_EXISTS = 20002
    CATEGORY_NOT_FOUND = 20003
    INSUFFICIENT_STOCK = 20004
    PRODUCT_OUT_OF_STOCK = 20005
    PRODUCT_INACTIVE = 20006
    
    # 购物车相关错误 (30xxx)
    CART_ITEM_NOT_FOUND = 30001
    CART_IS_EMPTY = 30002
    INVALID_QUANTITY = 30003
    
    # 订单相关错误 (40xxx)
    ORDER_NOT_FOUND = 40001
    ORDER_CANNOT_BE_CANCELLED = 40002
    ORDER_ALREADY_PAID = 40003
    ORDER_ALREADY_SHIPPED = 40004
    ORDER_ALREADY_CANCELLED = 40005
    
    # 认证授权相关错误 (50xxx)
    UNAUTHORIZED = 50001
    FORBIDDEN = 50002
    INVALID_TOKEN = 50003
    TOKEN_EXPIRED = 50004
    
    # 邀请码相关错误 (60xxx)
    INVITE_CODE_NOT_FOUND = 60001
    INVALID_INVITE_CODE = 60002
    INVITE_CODE_ALREADY_USED = 60003
    INVITE_CODE_EXPIRED = 60004
    
    # 系统通用错误 (99xxx)
    INTERNAL_SERVER_ERROR = 99001
    DATABASE_ERROR = 99002
    VALIDATION_ERROR = 99003


# ==================== 自定义异常类 ====================

class BusinessException(Exception):
    """业务异常基类
    
    所有业务异常都应继承此类，用于处理业务逻辑中的错误
    
    Attributes:
        code: 错误码
        message: 错误消息
        data: 错误详情数据
    """
    def __init__(self, code: int, message: str, data: Optional[Any] = None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(message)


class UserNotFoundException(BusinessException):
    """用户不存在异常"""
    def __init__(self, user_id: Optional[int] = None):
        message = f"用户不存在 (ID: {user_id})" if user_id else "用户不存在"
        super().__init__(ErrorCode.USER_NOT_FOUND, message, {"user_id": user_id})


class UserAlreadyExistsException(BusinessException):
    """用户已存在异常"""
    def __init__(self, username: Optional[str] = None):
        message = f"用户名已存在: {username}" if username else "用户名已存在"
        super().__init__(ErrorCode.USER_ALREADY_EXISTS, message, {"username": username})


class EmailAlreadyExistsException(BusinessException):
    """邮箱已被注册异常"""
    def __init__(self, email: Optional[str] = None):
        message = f"邮箱已被注册: {email}" if email else "邮箱已被注册"
        super().__init__(ErrorCode.EMAIL_ALREADY_EXISTS, message, {"email": email})


class UserDisabledException(BusinessException):
    """用户已被禁用异常"""
    def __init__(self, user_id: Optional[int] = None):
        message = "登录失败：当前账号暂未被授权登录系统。"
        super().__init__(ErrorCode.USER_DISABLED, message, {"user_id": user_id})


class InvalidPasswordException(BusinessException):
    """密码错误异常"""
    def __init__(self):
        super().__init__(ErrorCode.INVALID_PASSWORD, "用户名或密码错误")


class ProductNotFoundException(BusinessException):
    """商品不存在异常"""
    def __init__(self, product_id: Optional[int] = None):
        message = f"商品不存在 (ID: {product_id})" if product_id else "商品不存在"
        super().__init__(ErrorCode.PRODUCT_NOT_FOUND, message, {"product_id": product_id})


class ProductInactiveException(BusinessException):
    """商品已下架异常"""
    def __init__(self, product_id: Optional[int] = None):
        message = f"商品已下架 (ID: {product_id})" if product_id else "商品已下架"
        super().__init__(ErrorCode.PRODUCT_INACTIVE, message, {"product_id": product_id})


class CategoryNotFoundException(BusinessException):
    """商品分类不存在异常"""
    def __init__(self, category_id: Optional[int] = None):
        message = f"商品分类不存在 (ID: {category_id})" if category_id else "商品分类不存在"
        super().__init__(ErrorCode.CATEGORY_NOT_FOUND, message, {"category_id": category_id})


class InsufficientStockException(BusinessException):
    """库存不足异常"""
    def __init__(self, product_id: int, requested: int, available: int):
        message = f"库存不足，商品ID: {product_id}，请求: {requested}，可用: {available}"
        super().__init__(ErrorCode.INSUFFICIENT_STOCK, message, {
            "product_id": product_id,
            "requested": requested,
            "available": available
        })


class CartItemNotFoundException(BusinessException):
    """购物车项不存在异常"""
    def __init__(self, cart_item_id: Optional[int] = None):
        message = f"购物车项不存在 (ID: {cart_item_id})" if cart_item_id else "购物车项不存在"
        super().__init__(ErrorCode.CART_ITEM_NOT_FOUND, message, {"cart_item_id": cart_item_id})


class CartIsEmptyException(BusinessException):
    """购物车为空异常"""
    def __init__(self):
        super().__init__(ErrorCode.CART_IS_EMPTY, "购物车为空，无法创建订单")


class InvalidQuantityException(BusinessException):
    """无效数量异常"""
    def __init__(self, quantity: int):
        super().__init__(ErrorCode.INVALID_QUANTITY, f"无效的数量: {quantity}", {"quantity": quantity})


class OrderNotFoundException(BusinessException):
    """订单不存在异常"""
    def __init__(self, order_id: Optional[int] = None):
        message = f"订单不存在 (ID: {order_id})" if order_id else "订单不存在"
        super().__init__(ErrorCode.ORDER_NOT_FOUND, message, {"order_id": order_id})


class OrderCannotBeCancelledException(BusinessException):
    """订单无法取消异常"""
    def __init__(self, order_id: int, current_status: str):
        message = f"订单无法取消，订单ID: {order_id}，当前状态: {current_status}"
        super().__init__(ErrorCode.ORDER_CANNOT_BE_CANCELLED, message, {
            "order_id": order_id,
            "current_status": current_status
        })


class UnauthorizedException(BusinessException):
    """未授权异常"""
    def __init__(self, message: str = "未授权访问"):
        super().__init__(ErrorCode.UNAUTHORIZED, message)


class ForbiddenException(BusinessException):
    """权限不足异常"""
    def __init__(self, message: str = "权限不足"):
        super().__init__(ErrorCode.FORBIDDEN, message)


class InviteCodeNotFoundException(BusinessException):
    """邀请码不存在异常"""
    def __init__(self, invite_code_id: Optional[int] = None):
        message = f"邀请码不存在 (ID: {invite_code_id})" if invite_code_id else "邀请码不存在"
        super().__init__(ErrorCode.INVITE_CODE_NOT_FOUND, message, {"invite_code_id": invite_code_id})


class InvalidInviteCodeException(BusinessException):
    """无效邀请码异常"""
    def __init__(self, code: Optional[str] = None):
        message = f"无效的邀请码: {code}" if code else "无效的邀请码"
        super().__init__(ErrorCode.INVALID_INVITE_CODE, message, {"code": code})


class InviteCodeAlreadyUsedException(BusinessException):
    """邀请码已被使用异常"""
    def __init__(self, code: Optional[str] = None):
        message = f"邀请码已被使用: {code}" if code else "邀请码已被使用"
        super().__init__(ErrorCode.INVITE_CODE_ALREADY_USED, message, {"code": code})


class InviteCodeExpiredException(BusinessException):
    """邀请码已过期异常"""
    def __init__(self, code: Optional[str] = None):
        message = f"邀请码已过期: {code}" if code else "邀请码已过期"
        super().__init__(ErrorCode.INVITE_CODE_EXPIRED, message, {"code": code})


# ==================== 全局异常处理器 ====================

async def business_exception_handler(request: Request, exc: BusinessException) -> JSONResponse:
    """业务异常处理器
    
    处理所有业务异常，返回统一的错误响应格式
    
    Args:
        request: 请求对象
        exc: 业务异常对象
    
    Returns:
        JSONResponse: 格式化的错误响应
    """
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error(code=exc.code, message=exc.message, data=exc.data)
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """请求验证异常处理器
    
    处理FastAPI的请求验证异常，返回格式化的错误信息
    
    Args:
        request: 请求对象
        exc: 请求验证异常对象
    
    Returns:
        JSONResponse: 格式化的错误响应
    """
    errors = []
    for error_item in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error_item["loc"]),
            "message": error_item["msg"],
            "type": error_item["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error(
            code=ErrorCode.VALIDATION_ERROR,
            message="请求参数验证失败",
            data={"errors": errors}
        )
    )


async def database_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """数据库异常处理器
    
    处理SQLAlchemy数据库异常，返回格式化的错误信息
    
    Args:
        request: 请求对象
        exc: 数据库异常对象
    
    Returns:
        JSONResponse: 格式化的错误响应
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error(
            code=ErrorCode.DATABASE_ERROR,
            message="数据库操作失败",
            data={"detail": str(exc)}
        )
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """通用异常处理器
    
    处理所有未捕获的异常，返回格式化的错误信息
    
    Args:
        request: 请求对象
        exc: 异常对象
    
    Returns:
        JSONResponse: 格式化的错误响应
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error(
            code=ErrorCode.INTERNAL_SERVER_ERROR,
            message="服务器内部错误",
            data={"detail": str(exc)}
        )
    )
