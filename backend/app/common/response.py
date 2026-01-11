"""通用响应模型

定义统一的API响应格式，包括：
- 通用响应结构
- 成功响应
- 错误响应
- 分页响应
"""

from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field


T = TypeVar('T')


class Response(BaseModel, Generic[T]):
    """通用响应模型
    
    所有API接口都应返回此格式的响应，确保前后端交互的一致性
    
    Attributes:
        code: 响应状态码，200表示成功，其他表示错误
        message: 响应消息，描述操作结果
        data: 响应数据，成功时包含具体数据，失败时为None
    """
    code: int = Field(default=200, description="响应状态码")
    message: str = Field(default="success", description="响应消息")
    data: Optional[T] = Field(default=None, description="响应数据")


class SuccessResponse(Response[T]):
    """成功响应模型
    
    用于表示操作成功的响应，默认code为200，message为success
    
    Attributes:
        code: 固定为200
        message: 固定为"success"
        data: 成功时返回的数据
    """
    code: int = Field(default=200, description="响应状态码")
    message: str = Field(default="success", description="响应消息")
    data: T = Field(description="响应数据")


class ErrorResponse(Response[T]):
    """错误响应模型
    
    用于表示操作失败的响应，包含错误信息和错误码
    
    Attributes:
        code: 错误码，对应具体的业务错误
        message: 错误消息，描述错误原因
        data: 错误时为None
    """
    code: int = Field(description="错误码")
    message: str = Field(description="错误消息")
    data: Optional[T] = Field(default=None, description="响应数据")


class PaginationMeta(BaseModel):
    """分页元数据
    
    描述分页信息的元数据
    
    Attributes:
        total: 总记录数
        page: 当前页码
        page_size: 每页记录数
        total_pages: 总页数
    """
    total: int = Field(description="总记录数")
    page: int = Field(description="当前页码")
    page_size: int = Field(description="每页记录数")
    total_pages: int = Field(description="总页数")


class PaginatedResponse(Response[T]):
    """分页响应模型
    
    用于返回分页数据的响应
    
    Attributes:
        code: 响应状态码
        message: 响应消息
        data: 分页数据列表
        meta: 分页元数据
    """
    code: int = Field(default=200, description="响应状态码")
    message: str = Field(default="success", description="响应消息")
    data: list[T] = Field(description="分页数据列表")
    meta: PaginationMeta = Field(description="分页元数据")


def success(data: Optional[Any] = None, message: str = "success") -> dict:
    """创建成功响应
    
    Args:
        data: 响应数据，默认为None
        message: 响应消息，默认为"success"
    
    Returns:
        dict: 格式化的成功响应字典
    
    Example:
        >>> success({"id": 1, "name": "test"})
        {"code": 200, "message": "success", "data": {"id": 1, "name": "test"}}
        
        >>> success(message="操作成功")
        {"code": 200, "message": "操作成功", "data": None}
    """
    return {
        "code": 200,
        "message": message,
        "data": data
    }


def error(code: int, message: str, data: Optional[Any] = None) -> dict:
    """创建错误响应
    
    Args:
        code: 错误码
        message: 错误消息
        data: 错误详情数据，默认为None
    
    Returns:
        dict: 格式化的错误响应字典
    
    Example:
        >>> error(10001, "用户名已存在")
        {"code": 10001, "message": "用户名已存在", "data": None}
        
        >>> error(20001, "商品不存在", {"product_id": 123})
        {"code": 20001, "message": "商品不存在", "data": {"product_id": 123}}
    """
    return {
        "code": code,
        "message": message,
        "data": data
    }


def paginated(data: list, total: int, page: int, page_size: int, message: str = "success") -> dict:
    """创建分页响应
    
    Args:
        data: 分页数据列表
        total: 总记录数
        page: 当前页码
        page_size: 每页记录数
        message: 响应消息，默认为"success"
    
    Returns:
        dict: 格式化的分页响应字典
    
    Example:
        >>> paginated([{"id": 1}, {"id": 2}], 100, 1, 10)
        {
            "code": 200,
            "message": "success",
            "data": [{"id": 1}, {"id": 2}],
            "meta": {
                "total": 100,
                "page": 1,
                "page_size": 10,
                "total_pages": 10
            }
        }
    """
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    
    return {
        "code": 200,
        "message": message,
        "data": data,
        "meta": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    }
