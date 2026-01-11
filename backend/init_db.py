from app.core.database import engine, Base
from app.models import user, product, cart, order, category


def init_db():
    """
    初始化数据库表（仅用于开发环境）
    
    注意：
    - 此方法直接创建所有表，不记录迁移历史
    - 不支持回滚操作
    - 生产环境请使用：alembic upgrade head
    
    开发环境快速重置：
    1. 删除数据库：DROP DATABASE ecommerce;
    2. 创建数据库：CREATE DATABASE ecommerce;
    3. 运行此脚本：python init_db.py
    """
    Base.metadata.create_all(bind=engine)
    print("数据库表创建成功！")
    print("注意：这是开发环境的快速初始化方式，生产环境请使用 Alembic 迁移")


if __name__ == "__main__":
    init_db()
