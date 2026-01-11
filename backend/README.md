# 电商内部运营系统后端

基于 FastAPI 的轻量级电商后端系统，提供商品管理、购物车、订单管理等核心功能。

## 技术栈

- **框架**: Python FastAPI
- **数据库**: MySQL 8.0
- **ORM**: SQLAlchemy
- **认证**: JWT (JSON Web Token)
- **权限控制**: RBAC (基于角色的访问控制)
- **代码规范**: Python PEP 8
- **类型注解**: 使用 Python 类型提示

## 功能特性

### 用户认证与授权
- 用户注册（需要邀请码）
- 用户登录
- JWT Token 认证
- 基于角色的权限控制（普通用户/管理员）
- 邀请码管理（管理员）

### 商品管理
- 商品列表查询（支持分页）
- 商品详情查看
- 商品创建、更新、删除（管理员）

### 购物车管理
- 查看购物车
- 添加商品到购物车
- 更新购物车商品数量
- 删除购物车商品
- 清空购物车

### 订单管理
- 从购物车创建订单
- 查看订单列表和详情
- 更新订单状态（管理员）
- 取消订单
- 事务处理保证数据一致性

## 项目结构

```
backend/
├── app/
│   ├── alembic/          # 数据库迁移
│   │   ├── versions/     # 迁移脚本
│   │   │   └── d40569f9945a_初始化数据库表.py
│   │   ├── env.py        # Alembic 环境配置
│   │   └── script.py.mako  # 迁移脚本模板
│   ├── api/              # API 路由
│   │   ├── __init__.py
│   │   ├── auth.py       # 认证接口
│   │   ├── products.py   # 商品接口
│   │   ├── cart.py       # 购物车接口
│   │   └── orders.py     # 订单接口
│   ├── common/           # 公共模块
│   │   ├── __init__.py
│   │   ├── response.py   # 统一响应格式
│   │   └── exceptions.py # 自定义异常
│   ├── core/             # 核心配置
│   │   ├── __init__.py
│   │   ├── config.py     # 配置文件
│   │   ├── database.py   # 数据库配置
│   │   ├── security.py   # 安全相关
│   │   └── deps.py       # 依赖注入
│   ├── crud/             # 数据库操作
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   └── invite_code.py
│   ├── models/           # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── category.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   └── invite_code.py
│   ├── schemas/          # Pydantic 模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   └── invite_code.py
│   └── __init__.py
├── docs/
│   └── 需求文档.md       # 详细需求文档
├── main.py               # 应用入口
├── init_db.py            # 数据库初始化（仅用于开发环境）
├── init_admin.py         # 初始化管理员用户和测试邀请码（仅用于开发环境）
├── alembic.ini           # Alembic 配置文件
├── pyproject.toml        # 项目配置和依赖
├── .env.example          # 环境变量示例
└── README.md             # 本文档
```

## 快速开始

### 1. 环境准备

确保已安装 Python 3.8+ 和 MySQL 8.0+

### 2. 安装 uv

```bash
# linux 临时设置镜像源
export PIP_INDEX_URL=https://mirrors.ustc.edu.cn/pypi/simple/

# windows 临时设置镜像源
set PIP_INDEX_URL=https://mirrors.ustc.edu.cn/pypi/simple/

# 使用 pip 安装 uv
pip install uv

# 或者使用官方安装脚本
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 3. 安装依赖

```bash
# linux 临时设置镜像源
export UV_INDEX_URL=https://mirrors.ustc.edu.cn/pypi/simple/

# windows 临时设置镜像源
set UV_INDEX_URL=https://mirrors.ustc.edu.cn/pypi/simple/

# 使用 uv 安装依赖
uv sync
```

### 4. 配置数据库

1. 创建 MySQL 数据库 `ecommerce`

```sql
CREATE DATABASE ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. 复制环境变量配置文件

```bash
cp .env.example .env
```

3. 修改 `.env` 文件中的数据库连接信息

```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/ecommerce
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. 初始化数据库

**方式一：使用 Alembic 迁移（推荐）**

```bash
uv run alembic upgrade head
```

**方式二：使用 init_db.py（仅开发环境）**

```bash
uv run python init_db.py
```

### 6. 初始化管理员用户和测试邀请码

在开发环境中，可以使用 `init_admin.py` 脚本快速创建管理员用户和测试邀请码：

```bash
uv run python init_admin.py
```

此脚本会自动完成以下操作：

1. **创建管理员用户**（如果不存在）
   - 用户名: `admin`
   - 密码: `admin123`
   - 邮箱: `admin@example.com`
   - 角色: `admin`

2. **创建测试邀请码**
   - 自动创建 5 个测试邀请码
   - 每个邀请码有效期为 30 天
   - 邀请码由管理员用户创建

**注意事项：**
- 此脚本仅用于开发环境快速初始化
- 生产环境请手动创建管理员用户并使用强密码
- 创建的测试邀请码可用于测试注册功能

**使用说明：**

初始化完成后，可以使用管理员账号登录系统：

1. 启动服务器: `uv run uvicorn app.main:app --reload`
2. 访问 API 文档: http://localhost:8000/docs
3. 使用管理员账号登录:
   - 用户名: `admin`
   - 密码: `admin123`
4. 登录后可以在 `/api/invite-codes` 接口创建更多邀请码

### 7. 启动开发服务器

```bash
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000/docs 查看 API 文档

### 8. 数据库迁移管理

当需要修改数据库表结构时，使用 Alembic 进行迁移管理：

```bash
# 生成初始化数据库表的迁移脚本
uv run alembic revision --autogenerate -m "初始化数据库表"

# 查看迁移历史
uv run alembic history

# 数据库已经执行到了 003 版本（添加邀请码表），所以表已经存在。需要先标记数据库为 003 版本，然后再执行最新的表注释迁移：
uv run alembic stamp 003

# 升级到最新版本
uv run alembic upgrade head

# 升级到指定版本
uv run alembic upgrade <revision_id>

# 回滚一个版本
uv run alembic downgrade -1

# 回滚到指定版本
uv run alembic downgrade <revision_id>

# 查看当前版本
uv run alembic current

# 创建一个新的、空的 Alembic 迁移脚本（.py 文件），用于手动编写自定义数据库变更逻辑，例如添加表或列的注释（COMMENT）。
# uv run alembic revision -m "add_table_comments"

```

**迁移工作流程：**

1. 修改 `app/models/` 中的数据模型
2. 运行 `uv run alembic revision --autogenerate -m "描述变更"`
3. 检查生成的迁移脚本（在 `app/alembic/versions/` 目录）
4. 如有必要，手动调整迁移脚本
5. 运行 `uv run alembic upgrade head` 应用迁移

### 9. 访问 API 文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 统一响应格式和异常处理

### 响应格式

所有 API 端点使用统一的响应格式，确保客户端能够一致地处理响应。

#### 成功响应

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com"
  }
}
```

#### 分页响应

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "商品1",
      "price": 99.99
    },
    {
      "id": 2,
      "name": "商品2",
      "price": 199.99
    }
  ],
  "meta": {
    "total": 150,
    "page": 1,
    "page_size": 10,
    "total_pages": 15
  }
}
```

**分页元数据说明**：
- `total`: 总记录数
- `page`: 当前页码（从1开始）
- `page_size`: 每页记录数
- `total_pages`: 总页数

**分页参数说明**：
- 查询参数使用 `skip` 和 `limit` 进行分页
- `skip`: 跳过的记录数（默认为0）
- `limit`: 返回的记录数限制（默认为100）
- 当前页码计算：`page = skip // limit + 1`
- 总页数计算：`total_pages = (total + page_size - 1) // page_size`

#### 错误响应

```json
{
  "code": 40001,
  "message": "订单不存在",
  "data": {
    "order_id": 123
  }
}
```

### 错误码定义

系统使用统一的错误码体系，按照模块分类：

| 错误码范围 | 模块 | 说明 |
|-----------|------|------|
| 10xxx | 用户相关 | 用户不存在、用户已存在、邮箱已存在等 |
| 20xxx | 商品相关 | 商品不存在、库存不足、商品已下架等 |
| 30xxx | 购物车相关 | 购物车项不存在、购物车为空等 |
| 40xxx | 订单相关 | 订单不存在、订单无法取消等 |
| 50xxx | 认证授权 | 未授权、权限不足、token无效等 |
| 60xxx | 邀请码相关 | 邀请码不存在、无效邀请码、邀请码已使用等 |
| 99xxx | 系统通用 | 内部错误、数据库错误、验证错误等 |

### 常见错误码

#### 用户相关 (10xxx)
- `10001` - 用户不存在
- `10002` - 用户名已存在
- `10003` - 邮箱已存在
- `10004` - 用户已被禁用
- `10005` - 密码错误

#### 商品相关 (20xxx)
- `20001` - 商品不存在
- `20002` - 商品已存在
- `20003` - 分类不存在
- `20004` - 库存不足
- `20005` - 商品已下架

#### 购物车相关 (30xxx)
- `30001` - 购物车项不存在
- `30002` - 购物车为空
- `30003` - 数量无效

#### 订单相关 (40xxx)
- `40001` - 订单不存在
- `40002` - 订单无法取消
- `40003` - 订单已支付
- `40004` - 订单已发货
- `40005` - 订单已取消

#### 认证授权 (50xxx)
- `50001` - 未授权
- `50002` - 权限不足
- `50003` - Token无效
- `50004` - Token已过期

#### 邀请码相关 (60xxx)
- `60001` - 邀请码不存在
- `60002` - 无效的邀请码
- `60003` - 邀请码已被使用
- `60004` - 邀请码已过期

#### 系统通用 (99xxx)
- `99001` - 内部服务器错误
- `99002` - 数据库错误
- `99003` - 验证错误

### 异常处理

系统实现了全局异常处理器，自动捕获并格式化各类异常：

1. **业务异常** - 使用自定义异常类抛出，自动转换为标准错误响应
2. **验证异常** - 自动捕获 Pydantic 验证错误并返回详细错误信息
3. **数据库异常** - 捕获数据库操作错误并返回友好的错误消息
4. **HTTP 异常** - 处理 FastAPI 内置的 HTTP 异常

### 错误处理示例

#### 业务异常处理

```python
from app.common.exceptions import OrderNotFoundException, BusinessException

def get_order_detail(order_id: int):
    order = get_order_by_id(order_id)
    if not order:
        raise OrderNotFoundException(order_id=order_id)
    
    if order.user_id != current_user.id:
        raise BusinessException(
            code=50002,
            message="无权访问此订单",
            data={"order_id": order_id}
        )
    
    return order
```

#### 客户端错误处理

```javascript
// 前端错误处理示例
async function fetchOrder(orderId) {
  try {
    const response = await fetch(`/api/orders/${orderId}`);
    const result = await response.json();
    
    if (result.code === 200) {
      return result.data;
    } else {
      // 处理业务错误
      switch (result.code) {
        case 40001:
          alert('订单不存在');
          break;
        case 50002:
          alert('无权访问此订单');
          break;
        default:
          alert(result.message || '未知错误');
      }
    }
  } catch (error) {
    // 处理网络错误或其他异常
    console.error('请求失败:', error);
    alert('网络错误，请稍后重试');
  }
}
```

## API 使用示例

### 用户注册

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123",
    "invite_code": "ABC123XYZ"
  }'
```

### 用户登录

支持使用用户名或邮箱登录：

```bash
# 使用用户名登录
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=password123"

# 使用邮箱登录
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=password123"
```

### 创建商品（管理员）

```bash
curl -X POST "http://localhost:8000/api/products" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "商品名称",
    "description": "商品描述",
    "price": 99.99,
    "stock": 100
  }'
```

### 添加到购物车

```bash
curl -X POST "http://localhost:8000/api/cart" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

### 创建订单

```bash
curl -X POST "http://localhost:8000/api/orders/from-cart" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "收货地址",
    "contact_phone": "13800138000"
  }'
```

### 创建邀请码（管理员）

```bash
curl -X POST "http://localhost:8000/api/invite-codes" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "expires_at": "2026-12-31T23:59:59"
  }'
```

### 批量创建邀请码（管理员）

```bash
curl -X POST "http://localhost:8000/api/invite-codes/batch" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "count": 10,
    "expires_at": "2026-12-31T23:59:59"
  }'
```

### 查看邀请码列表（管理员）

```bash
curl -X GET "http://localhost:8000/api/invite-codes" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

### 查看邀请码详情（管理员）

```bash
curl -X GET "http://localhost:8000/api/invite-codes/1" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

### 删除邀请码（管理员）

```bash
curl -X DELETE "http://localhost:8000/api/invite-codes/1" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

## 数据模型

### 用户 (User)
- id: 用户ID
- username: 用户名
- email: 邮箱
- role: 角色 (user/admin)
- is_active: 是否激活

### 商品 (Product)
- id: 商品ID
- name: 商品名称
- description: 商品描述
- price: 价格
- stock: 库存
- is_active: 是否上架

### 购物车 (Cart)
- id: 购物车项ID
- user_id: 用户ID
- product_id: 商品ID
- quantity: 数量

### 订单 (Order)
- id: 订单ID
- user_id: 用户ID
- total_amount: 总金额
- status: 订单状态
- shipping_address: 收货地址
- contact_phone: 联系电话

### 邀请码 (InviteCode)
- id: 邀请码ID
- code: 邀请码（32位字符串）
- status: 状态（unused/used/expired）
- creator_id: 创建者ID（管理员）
- used_by_id: 使用者ID
- expires_at: 过期时间
- used_at: 使用时间
- created_at: 创建时间
- updated_at: 更新时间

## 权限说明

### 普通用户权限
- 查看商品列表和详情
- 管理自己的购物车
- 创建和查看自己的订单
- 取消自己的订单（仅待支付状态）

### 管理员权限
- 所有普通用户权限
- 创建、更新、删除商品
- 查看所有用户
- 更新用户信息
- 查看所有订单（包含用户信息）
- 更新订单状态
- 创建邀请码
- 查看邀请码列表和详情
- 删除邀请码

## 邀请码注册机制

系统采用邀请码注册机制，确保只有获得邀请码的用户才能注册账号。

### 邀请码特性

- **唯一性**: 每个邀请码都是唯一的32位字符串
- **状态管理**: 邀请码有三种状态（未使用/已使用/已过期）
- **过期控制**: 支持设置邀请码的过期时间
- **使用追踪**: 记录邀请码的创建者、使用者和使用时间
- **批量创建**: 支持管理员批量创建邀请码

### 邀请码状态

| 状态 | 说明 | 可用性 |
|------|------|--------|
| `unused` | 未使用 | 可用于注册 |
| `used` | 已使用 | 不可用于注册 |
| `expired` | 已过期 | 不可用于注册 |

### 注册流程

1. 管理员创建邀请码（可设置过期时间）
2. 管理员将邀请码分发给目标用户
3. 用户使用邀请码进行注册
4. 系统验证邀请码的有效性（存在、未使用、未过期）
5. 注册成功后，邀请码状态自动更新为"已使用"
6. 系统记录邀请码的使用者和使用时间

### 邀请码验证规则

- 邀请码必须存在于数据库中
- 邀请码状态必须为"未使用"
- 邀请码未过期（如果设置了过期时间）
- 每个邀请码只能使用一次

### 邮箱使用说明

- 邮箱仅用于记录和登录验证
- 系统不会发送任何邮件（包括验证邮件、通知邮件等）
- 邮箱地址用于唯一性验证，确保每个邮箱只能注册一个账号
- 用户可以使用邮箱和密码进行登录

## 事务处理

系统在以下场景使用事务保证数据一致性：

1. **创建订单**
   - 验证库存
   - 扣减库存
   - 创建订单和订单项
   - 清空购物车
   - 任一步骤失败则全部回滚

2. **取消订单**
   - 验证订单状态
   - 恢复库存
   - 更新订单状态
   - 任一步骤失败则全部回滚

## 安全性

- 密码使用 bcrypt 加密存储
- JWT Token 认证
- 基于角色的权限控制 (RBAC)
- 输入验证和类型检查
- SQL 注入防护（使用 ORM）

## 数据库迁移

项目使用 Alembic 进行数据库迁移管理，确保数据库结构的版本控制和可追溯性。

### 迁移文件结构

```
app/alembic/
├── versions/           # 迁移脚本目录
│   ├── 001_initial.py # 初始迁移
│   └── 002_add_field.py # 后续迁移
├── env.py             # Alembic 环境配置
└── script.py.mako     # 迁移脚本模板
```

### 常见迁移场景

**1. 添加新字段**

```python
# 修改 app/models/product.py
class Product(Base):
    __tablename__ = "products"
    
    # ... 现有字段 ...
    category = Column(String(100))  # 新增字段
```

```bash
# 生成迁移
uv run alembic revision --autogenerate -m "添加商品分类字段"

# 应用迁移
uv run alembic upgrade head
```

**2. 修改字段类型**

```python
# 修改 app/models/user.py
class User(Base):
    __tablename__ = "users"
    
    email = Column(String(255))  # 从 100 改为 255
```

```bash
# 生成迁移
uv run alembic revision --autogenerate -m "扩展邮箱字段长度"

# 应用迁移
uv run alembic upgrade head
```

**3. 添加新表**

```python
# 新建 app/models/category.py
class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
```

```bash
# 生成迁移
uv run alembic revision --autogenerate -m "添加商品分类表"

# 应用迁移
uv run alembic upgrade head
```

**4. 删除字段（需要谨慎）**

```python
# 修改 app/models/product.py
class Product(Base):
    __tablename__ = "products"
    
    # 删除 image_url 字段
    # image_url = Column(String(500))
```

```bash
# 生成迁移
uv run alembic revision --autogenerate -m "移除商品图片URL字段"

# 检查生成的迁移脚本，确认要删除的字段
# 应用迁移（会丢失数据！）
uv run alembic upgrade head
```

### 迁移最佳实践

1. **始终先检查自动生成的迁移脚本**
   - Alembic 会自动检测模型变更，但可能不完全准确
   - 检查 `app/alembic/versions/` 中生成的脚本
   - 必要时手动调整 `upgrade()` 和 `downgrade()` 函数

2. **保持迁移的可逆性**
   - 确保 `downgrade()` 函数能正确回滚
   - 测试回滚操作：`uv run alembic downgrade -1`

3. **团队协作**
   - 每个功能变更对应一个迁移脚本
   - 迁移脚本提交到版本控制
   - 团队成员同步时运行 `uv run alembic upgrade head`

4. **生产环境注意事项**
   - 在生产环境应用迁移前，先在测试环境验证
   - 重要迁移前备份数据库
   - 考虑使用事务模式：`uv run alembic upgrade head --sql`
   - 大规模数据迁移考虑分批执行

5. **数据迁移**
   - 对于需要迁移现有数据的场景，在 `upgrade()` 函数中添加数据迁移逻辑
   - 使用 `op.execute()` 执行原生 SQL

```python
def upgrade() -> None:
    # 添加新字段
    op.add_column('users', sa.Column('nickname', sa.String(50), nullable=True))
    
    # 数据迁移：将 username 复制到 nickname
    op.execute("UPDATE users SET nickname = username")
    
    # 设置为非空
    op.alter_column('users', 'nickname', nullable=False)
```

## 扩展功能建议

- 支付接口集成
- 商品分类和搜索
- 用户评价系统
- 优惠券系统
- 物流跟踪
- 数据统计和分析
- 缓存机制（Redis）
- 消息队列（异步任务处理）

## 测试

建议进行以下测试：

1. **单元测试**
   - CRUD 操作测试
   - 业务逻辑测试
   - 权限控制测试

2. **集成测试**
   - API 接口测试
   - 事务处理测试
   - 认证流程测试

3. **性能测试**
   - 并发请求测试
   - 数据库查询性能测试
   - API 响应时间测试

## 注意事项

1. 生产环境请修改 `SECRET_KEY` 为强密码
2. 建议使用 HTTPS 保护 API 通信
3. 定期备份数据库
4. 监控系统性能和日志
5. 根据实际需求调整数据库连接池配置

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue。
