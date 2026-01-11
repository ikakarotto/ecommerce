<template>
  <div id="app">
    <!-- 顶部导航栏 -->
    <nav class="navbar">
      <div class="nav-container">
        <div class="nav-left">
          <router-link to="/" class="logo">电商内部运营系统</router-link>
          <router-link to="/products">商品列表</router-link>
        </div>
        <div class="nav-right">
          <!-- 未登录状态显示登录和注册链接 -->
          <div v-if="!isAuthenticated" class="nav-links">
            <router-link to="/login">登录</router-link>
            <router-link to="/register">注册</router-link>
          </div>
          <!-- 已登录状态显示用户信息和操作链接 -->
          <div v-else class="nav-links">
            <router-link to="/cart">购物车 ({{ cartCount }})</router-link>
            <router-link to="/orders">我的订单</router-link>
            <router-link v-if="isAdmin" to="/admin">管理后台</router-link>
            <router-link to="/profile" class="user-link">
              {{ userName }}
              <span v-if="isAdmin" class="user-badge">管理员</span>
            </router-link>
            <a href="#" @click.prevent="logout" class="logout-link">退出</a>
          </div>
        </div>
      </div>
    </nav>
    <!-- 主内容区域，用于渲染路由组件 -->
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// 计算属性：判断用户是否已登录
const isAuthenticated = computed(() => authStore.isAuthenticated)

// 计算属性：判断用户是否为管理员
const isAdmin = computed(() => authStore.isAdmin)

// 计算属性：获取购物车商品数量
const cartCount = computed(() => authStore.cartCount)

// 计算属性：获取用户名（优先显示用户名，没有则显示邮箱）
const userName = computed(() => {
  const user = authStore.user
  if (user?.username) {
    return user.username
  }
  if (user?.email) {
    return user.email
  }
  return '用户'
})

// 退出登录方法
const logout = async () => {
  await authStore.logout()
  router.push('/login')
}

// 组件挂载时初始化认证状态
onMounted(() => {
  authStore.initAuth()
})
</script>

<style>
/* 全局样式重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: #f5f5f5;
  color: #333;
}

/* 导航栏样式 */
.navbar {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 1rem 0;
  position: sticky;
  top: 0;
  z-index: 1000;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-left {
  display: flex;
  align-items: center;
  gap: 30px;
}

.nav-right {
  display: flex;
  align-items: center;
}

.logo {
  font-size: 1.5rem;
  font-weight: bold;
  color: #4CAF50;
  text-decoration: none;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 20px;
}

.nav-links a,
.nav-links router-link {
  text-decoration: none;
  color: #333;
  font-weight: 500;
  transition: color 0.3s;
}

.nav-links a:hover,
.nav-links router-link:hover {
  color: #4CAF50;
}

/* 用户链接样式 */
.user-link {
  display: flex;
  align-items: center;
  gap: 6px;
}

.user-badge {
  background-color: #2196F3;
  color: white;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 500;
}

.logout-link {
  color: #666;
  font-size: 14px;
  margin-left: 10px;
}

.logout-link:hover {
  color: #f44336;
}

/* 主内容区域样式 */
.main-content {
  max-width: 1200px;
  margin: 20px auto;
  padding: 0 20px;
}

/* 通用按钮样式 */
.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s;
}

.btn-primary {
  background-color: #4CAF50;
  color: white;
}

.btn-primary:hover {
  background-color: #45a049;
}

.btn-secondary {
  background-color: #2196F3;
  color: white;
}

.btn-secondary:hover {
  background-color: #0b7dda;
}

.btn-danger {
  background-color: #f44336;
  color: white;
}

.btn-danger:hover {
  background-color: #da190b;
}

.btn-success {
  background-color: #4CAF50;
  color: white;
}

.btn-success:hover {
  background-color: #45a049;
}

/* 表单组样式 */
.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: 500;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
  outline: none;
  border-color: #4CAF50;
}

/* 卡片样式 */
.card {
  background-color: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  margin-bottom: 20px;
}

/* 提示信息样式 */
.alert {
  padding: 12px 20px;
  border-radius: 4px;
  margin-bottom: 15px;
}

.alert-error {
  background-color: #ffebee;
  color: #c62828;
  border: 1px solid #ffcdd2;
}

.alert-success {
  background-color: #e8f5e9;
  color: #2e7d32;
  border: 1px solid #c8e6c9;
}

/* 加载状态样式 */
.loading {
  text-align: center;
  padding: 20px;
  color: #666;
}
</style>
