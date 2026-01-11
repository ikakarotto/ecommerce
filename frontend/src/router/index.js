/**
 * Vue Router 路由配置文件
 * @description 定义应用的所有路由规则和导航守卫
 * @author DevOps Team
 * @created 2025-01-10
 */

import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// 路由配置数组
const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue')
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue')
  },
  {
    path: '/products',
    name: 'Products',
    component: () => import('@/views/Products.vue')
  },
  {
    path: '/products/:id',
    name: 'ProductDetail',
    component: () => import('@/views/ProductDetail.vue')
  },
  {
    path: '/cart',
    name: 'Cart',
    component: () => import('@/views/Cart.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/checkout',
    name: 'Checkout',
    component: () => import('@/views/Checkout.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/orders',
    name: 'Orders',
    component: () => import('@/views/Orders.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/orders/:id',
    name: 'OrderDetail',
    component: () => import('@/views/OrderDetail.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('@/views/Admin.vue'),
    meta: { requiresAuth: true, requiresAdmin: true }
  }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局前置守卫：进行权限验证
// @description 在每次路由导航前检查用户权限，确保已登录用户的信息已加载
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  // 如果存在 token 但用户信息未加载，先加载用户信息
  // 这样可以避免页面刷新时因用户信息未加载而导致的权限误判
  if (authStore.token && !authStore.user) {
    try {
      await authStore.fetchUser()
    } catch (error) {
      console.error('加载用户信息失败:', error)
    }
  }

  // 检查路由是否需要登录
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  }
  // 检查路由是否需要管理员权限
  else if (to.meta.requiresAdmin && !authStore.isAdmin) {
    next('/')
  }
  // 通过验证，继续导航
  else {
    next()
  }
})

export default router
