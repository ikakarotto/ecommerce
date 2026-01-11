"""FastAPI应用主入口文件

这是FastAPI应用的主入口文件，负责：
- 创建FastAPI应用实例
- 配置CORS中间件
- 注册全局异常处理器
- 注册API路由
- 定义根路径和健康检查端点
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.api import auth, products, cart, orders, invite_codes
from app.common.exceptions import (
    BusinessException,
    business_exception_handler,
    validation_exception_handler,
    database_exception_handler,
    generic_exception_handler
)

# 创建FastAPI应用实例
# title: 应用名称
# version: 应用版本
# description: 应用描述（会显示在API文档中）
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="简易电商后端API"
)

# 配置CORS中间件
# 允许跨域请求，使前端可以调用后端API
# allow_origins: 允许的源，"*"表示允许所有源（生产环境应限制为具体域名）
# allow_credentials: 允许携带凭证（如cookies）
# allow_methods: 允许的HTTP方法
# allow_headers: 允许的请求头
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册全局异常处理器
# BusinessException: 业务逻辑异常
app.add_exception_handler(BusinessException, business_exception_handler)
# RequestValidationError: 请求参数验证异常
app.add_exception_handler(RequestValidationError, validation_exception_handler)
# SQLAlchemyError: 数据库操作异常
app.add_exception_handler(SQLAlchemyError, database_exception_handler)
# Exception: 通用异常（捕获所有未处理的异常）
app.add_exception_handler(Exception, generic_exception_handler)

# 注册API路由
# 所有路由都添加了"/api"前缀
# auth: 认证相关路由（注册、登录、用户管理）
app.include_router(auth.router, prefix="/api")
# products: 商品相关路由（商品查询、创建、更新、删除）
app.include_router(products.router, prefix="/api")
# cart: 购物车相关路由（购物车查询、添加、更新、删除）
app.include_router(cart.router, prefix="/api")
# orders: 订单相关路由（订单查询、创建、状态更新、取消）
app.include_router(orders.router, prefix="/api")
# invite_codes: 邀请码相关路由（邀请码创建、查询、更新、删除）
app.include_router(invite_codes.router, prefix="/api")


@app.get("/")
def read_root():
    """根路径端点
    
    返回应用的基本信息，包括欢迎消息、版本号和API文档链接
    
    Returns:
        dict: 包含应用信息的字典
    """
    return {
        "message": "OK",
        "version": settings.APP_VERSION,
    }


@app.get("/health")
def health_check():
    """健康检查端点
    
    用于监控应用是否正常运行
    
    Returns:
        dict: 包含健康状态的字典
    """
    return {"status": "healthy"}
