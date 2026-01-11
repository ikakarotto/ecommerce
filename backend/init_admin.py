from datetime import datetime, timedelta
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.crud.invite_code import create_invite_code
from app.schemas.invite_code import InviteCodeCreate
import bcrypt


def create_admin_user():
    """
    创建管理员用户
    
    Returns:
        User: 创建的管理员用户
    """
    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.username == "admin").first()
        if admin_user:
            print("管理员用户已存在，跳过创建")
            return admin_user
        
        password = "admin123"
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
        
        admin_user = User(
            username="admin",
            email="admin@example.com",
            hashed_password=hashed_password,
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("管理员用户创建成功！")
        print(f"用户名: {admin_user.username}")
        print(f"邮箱: {admin_user.email}")
        print(f"密码: admin123")
        print(f"角色: {admin_user.role}")
        
        return admin_user
    finally:
        db.close()


def create_test_invite_codes(admin_id: int):
    """
    创建测试邀请码
    
    Args:
        admin_id: 管理员用户ID
    """
    db = SessionLocal()
    try:
        codes = []
        
        for i in range(5):
            expires_at = datetime.now() + timedelta(days=30)
            invite_code_data = InviteCodeCreate(expires_at=expires_at)
            invite_code = create_invite_code(
                db=db,
                invite_code=invite_code_data,
                creator_id=admin_id
            )
            codes.append(invite_code)
        
        print(f"\n成功创建 {len(codes)} 个测试邀请码：")
        for i, code in enumerate(codes, 1):
            print(f"{i}. {code.code} (过期时间: {code.expires_at})")
        
        return codes
    finally:
        db.close()


def init_admin_and_codes():
    """
    初始化管理员用户和测试邀请码
    
    此脚本用于快速初始化开发环境，包括：
    1. 创建管理员用户（如果不存在）
    2. 创建测试邀请码
    """
    print("=" * 60)
    print("初始化管理员用户和测试邀请码")
    print("=" * 60)
    
    admin_user = create_admin_user()
    if admin_user:
        create_test_invite_codes(admin_user.id)
    
    print("\n" + "=" * 60)
    print("初始化完成！")
    print("=" * 60)
    print("\n使用说明：")
    print("1. 启动服务器: uv run uvicorn app.main:app --reload")
    print("2. 访问 API 文档: http://localhost:8000/docs")
    print("3. 使用管理员账号登录:")
    print("   - 用户名: admin")
    print("   - 密码: admin123")
    print("4. 登录后可以在 /invite-codes 接口创建更多邀请码")


if __name__ == "__main__":
    init_admin_and_codes()
