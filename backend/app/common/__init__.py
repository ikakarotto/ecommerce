"""通用模块

包含项目中的通用工具和组件：
- response: 统一的API响应格式
- exceptions: 自定义异常和错误码
"""

from app.common.response import (
    Response,
    SuccessResponse,
    ErrorResponse,
    PaginationMeta,
    PaginatedResponse,
    success,
    error,
    paginated
)

from app.common.exceptions import (
    ErrorCode,
    BusinessException,
    UserNotFoundException,
    UserAlreadyExistsException,
    EmailAlreadyExistsException,
    UserDisabledException,
    InvalidPasswordException,
    ProductNotFoundException,
    CategoryNotFoundException,
    InsufficientStockException,
    CartItemNotFoundException,
    CartIsEmptyException,
    InvalidQuantityException,
    OrderNotFoundException,
    OrderCannotBeCancelledException,
    UnauthorizedException,
    ForbiddenException,
    business_exception_handler,
    validation_exception_handler,
    database_exception_handler,
    generic_exception_handler
)

__all__ = [
    # Response
    "Response",
    "SuccessResponse",
    "ErrorResponse",
    "PaginationMeta",
    "PaginatedResponse",
    "success",
    "error",
    "paginated",
    
    # Exceptions
    "ErrorCode",
    "BusinessException",
    "UserNotFoundException",
    "UserAlreadyExistsException",
    "EmailAlreadyExistsException",
    "UserDisabledException",
    "InvalidPasswordException",
    "ProductNotFoundException",
    "CategoryNotFoundException",
    "InsufficientStockException",
    "CartItemNotFoundException",
    "CartIsEmptyException",
    "InvalidQuantityException",
    "OrderNotFoundException",
    "OrderCannotBeCancelledException",
    "UnauthorizedException",
    "ForbiddenException",
    "business_exception_handler",
    "validation_exception_handler",
    "database_exception_handler",
    "generic_exception_handler"
]
