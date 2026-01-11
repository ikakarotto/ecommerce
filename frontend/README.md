# 电商内部运营系统前端

基于 Vue 3 + Vite + Pinia 的电商前端系统，与 FastAPI 后端配合使用。

## 技术栈

- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP 客户端**: Axios
- **样式**: 原生 CSS

## 项目结构

```
frontend/
├── public/              # 静态资源
├── src/
│   ├── api/            # API 接口封装
│   ├── components/     # 公共组件
│   ├── router/         # 路由配置
│   ├── stores/         # Pinia 状态管理
│   ├── utils/          # 工具函数
│   ├── views/          # 页面组件
│   ├── App.vue         # 根组件
│   ├── main.js         # 应用入口
│   └── style.css       # 全局样式
├── index.html          # HTML 模板
├── package.json        # 项目依赖
└── vite.config.js      # Vite 配置
```

## 功能特性

### 用户功能
- 用户注册和登录（需要邀请码）
- 支持用户名或邮箱登录
- 密码二次确认
- JWT 认证和权限管理
- 个人信息管理

### 商品功能
- 商品列表展示（支持分页）
- 商品详情查看
- 商品搜索和过滤

### 购物车功能
- 添加商品到购物车
- 更新商品数量
- 删除购物车商品
- 清空购物车
- 实时计算总价
- 已下架商品显示"已下架"标签并置灰
- 已售罄商品显示"已售罄"标签
- 购物车数量持久化到 localStorage

### 订单功能
- 从购物车创建订单
- 查看订单列表
- 查看订单详情
- 取消订单
- 订单状态跟踪
- 管理员可查看所有用户的订单
- 管理员可更新订单状态

### 管理员功能
- 商品管理（增删改查）
- 订单管理（查看和更新状态）
- 用户管理

## 安装和运行

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 配置后端 API

确保后端服务运行在 `http://localhost:8000`，或修改 `vite.config.js` 中的代理配置。

### 3. 启动开发服务器

```bash
npm run dev
```

访问 `http://localhost:3000` 查看应用。

### 4. 构建生产版本

```bash
npm run build
```

构建产物将生成在 `dist/` 目录。

### 5. 预览生产版本

```bash
npm run preview
```

## API 接口

前端通过 Axios 调用后端 API，所有接口都在 `src/api/index.js` 中定义：

- `authAPI`: 认证相关接口
- `productAPI`: 商品相关接口
- `cartAPI`: 购物车相关接口
- `orderAPI`: 订单相关接口

### 统一响应格式

后端 API 采用统一的响应格式，Axios 拦截器会自动处理响应数据：

#### 成功响应

```json
{
  "code": 200,
  "message": "操作成功",
  "data": {},
  "meta": {}
}
```

Axios 拦截器会自动提取 `data` 字段，组件中直接使用返回的数据即可。

#### 错误响应

```json
{
  "code": 400,
  "message": "错误描述",
  "data": null
}
```

Axios 拦截器会自动将错误信息封装到 Error 对象的 `message` 属性中。

#### 错误处理

在组件中使用 try-catch 捕获错误：

```javascript
try {
  const data = await someAPI.method()
} catch (err) {
  console.error(err.message)
}
```

### Token 管理

- 登录成功后，JWT Token 会自动保存到 localStorage
- Axios 请求拦截器会自动在请求头中添加 `Authorization: Bearer {token}`
- Token 过期时（401 错误），会自动跳转到登录页

## 状态管理

使用 Pinia 进行状态管理，主要 Store：

- `authStore`: 用户认证状态，包含登录、注册、JWT 管理等

## 路由配置

路由配置在 `src/router/index.js` 中，包含：

- `/` - 首页
- `/login` - 登录页
- `/register` - 注册页
- `/products` - 商品列表
- `/products/:id` - 商品详情
- `/cart` - 购物车（需要登录）
- `/checkout` - 结算页（需要登录）
- `/orders` - 订单列表（需要登录）
- `/orders/:id` - 订单详情（需要登录）
- `/admin` - 管理后台（需要管理员权限）

## 开发说明

### 添加新页面

1. 在 `src/views/` 创建新的 Vue 组件
2. 在 `src/router/index.js` 添加路由配置
3. 在导航栏添加链接（如需要）

### 添加新 API

1. 在 `src/api/index.js` 添加 API 函数
2. 在组件中导入并使用

### 添加新状态

1. 在 `src/stores/` 创建新的 Pinia store
2. 在组件中使用 `useXxxStore()` 访问

## 注意事项

1. 确保 MySQL 数据库已正确配置并运行
2. 确保 FastAPI 后端服务已启动
3. 注册账号需要有效的邀请码，请从管理员处获取
4. 登录支持使用用户名或邮箱
5. 注册时需要确认密码，两次输入必须一致
6. 管理员账号需要在数据库中手动设置 role 为 'admin'
7. JWT Token 有效期为 30 分钟，过期后需要重新登录

## 测试账号

注册新账号需要有效的邀请码。建议先从管理员处获取邀请码，然后注册一个普通用户账号进行测试。如需管理员权限，需要在数据库中将用户的 role 字段设置为 'admin'。

## 浏览器支持

- Chrome (推荐)
- Firefox
- Safari
- Edge

## 许可证

MIT
