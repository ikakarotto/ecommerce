"""数据库连接配置

提供数据库连接引擎、会话工厂和依赖注入函数，包括：
- 数据库引擎配置
- 会话工厂配置
- 声明式基类
- 数据库会话依赖注入函数
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# 创建数据库引擎
# 使用配置文件中的数据库连接字符串
# pool_pre_ping=True 会在每次连接时检查连接是否有效
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=False  # 设置为True可以打印SQL语句，用于调试
)

# 创建会话工厂
# autocommit=False: 不自动提交事务
# autoflush=False: 不自动刷新会话
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建声明式基类
# 所有ORM模型都应继承自这个基类
Base = declarative_base()


def get_db():
    """获取数据库会话
    
    这是一个FastAPI依赖注入函数，用于在路由处理函数中获取数据库会话
    
    使用方式：
        @router.get("/items")
        def read_items(db: Session = Depends(get_db)):
            items = db.query(Item).all()
            return items
    
    该函数使用上下文管理器模式，确保会话在使用后被正确关闭
    
    Yields:
        Session: SQLAlchemy数据库会话对象
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        # 确保会话在使用后被关闭，避免连接泄漏
        db.close()
