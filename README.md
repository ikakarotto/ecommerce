# 电商内部运营系统

一个基于前后端分离的简易电商系统，包含完整的商品管理、购物车、订单管理等功能。

## 项目结构

```
ecommerce/
├── backend/           # 后端服务 (FastAPI)
│   ├── app/          # 应用代码
│   ├── main.py       # 应用入口
│   ├── pyproject.toml    # Python 依赖配置
│   ├── .env.example  # 环境变量示例
│   └── README.md     # 后端文档
├── frontend/         # 前端应用 (Vue.js)
│   ├── src/          # 源代码
│   ├── package.json  # 前端依赖配置
│   └── README.md     # 前端文档
└── README.md         # 项目总览（本文件）
```

## 技术栈

### 后端
- **框架**: Python FastAPI
- **数据库**: MySQL 8.0
- **ORM**: SQLAlchemy
- **认证**: JWT (JSON Web Token)
- **权限控制**: RBAC (基于角色的访问控制)

### 前端
- **框架**: Vue.js 3
- **构建工具**: Vite
- **HTTP 客户端**: Axios
- **路由**: Vue Router
- **状态管理**: Pinia

## 快速开始

### 后端服务

详细文档请查看 [backend/README.md](backend/README.md)

```bash
cd backend

# 安装依赖
uv sync

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库连接

# 初始化数据库
uv run alembic upgrade head

# 启动开发服务器
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

后端 API 文档：http://localhost:8000/docs

### 前端应用

详细文档请查看 [frontend/README.md](frontend/README.md)

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端应用：http://localhost:5173

## 功能特性

### 用户功能
- 用户注册和登录
- 商品浏览和搜索
- 购物车管理
- 订单创建和查询
- 订单状态跟踪

### 管理员功能
- 商品管理（增删改查）
- 用户管理
- 订单管理
- 数据统计

## 项目文档

- [后端文档](backend/README.md) - 后端 API 文档和使用说明
- [前端文档](frontend/README.md) - 前端开发文档
- [需求文档](backend/docs/需求文档.md) - 详细需求说明

## 开发环境要求

- Python 3.8+
- Node.js 16+
- MySQL 8.0+
- uv (Python 包管理器)

## 部署

### 使用 Docker Compose

```bash
docker-compose up -d
```

### 手动部署

参考各子项目的 README 文档进行部署。

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue。
