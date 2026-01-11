/**
 * 认证状态管理 Store
 * @description 使用 Pinia 管理用户认证状态、登录/登出功能、购物车数量等
 * @author DevOps Team
 * @created 2025-01-10
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI, cartAPI } from '@/api'

export const useAuthStore = defineStore('auth', () => {
  // 状态：存储 JWT token
  const token = ref(localStorage.getItem('token') || '')

  // 状态：存储用户信息
  const user = ref(null)

  // 状态：存储购物车商品数量（从 localStorage 读取初始值）
  const cartCount = ref(parseInt(localStorage.getItem('cartCount') || '0'))

  // 计算属性：判断用户是否已登录
  const isAuthenticated = computed(() => !!token.value)

  // 计算属性：判断用户是否为管理员
  const isAdmin = computed(() => user.value?.role === 'admin')

  /**
   * 设置 token
   * @param {string} newToken - 新的 JWT token
   */
  const setToken = (newToken) => {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('token', newToken)
    } else {
      localStorage.removeItem('token')
    }
  }

  /**
   * 设置用户信息
   * @param {object} userData - 用户数据对象
   */
  const setUser = (userData) => {
    user.value = userData
  }

  /**
   * 设置购物车商品数量
   * @param {number} count - 购物车商品数量
   */
  const setCartCount = (count) => {
    cartCount.value = count
    localStorage.setItem('cartCount', count.toString())
  }

  /**
   * 用户登录
   * @param {object} credentials - 登录凭证 {username, password}
   * @returns {Promise<boolean>} 登录是否成功
   * @throws {Error} 登录失败时抛出错误
   */
  const login = async (credentials) => {
    try {
      const response = await authAPI.login(credentials)
      const { access_token } = response
      setToken(access_token)
      await fetchUser()
      await fetchCartCount()
      return true
    } catch (error) {
      console.error('登录失败:', error)
      throw error
    }
  }

  /**
   * 用户注册
   * @param {object} userData - 注册数据 {username, password, email}
   * @returns {Promise<boolean>} 注册是否成功
   * @throws {Error} 注册失败时抛出错误
   */
  const register = async (userData) => {
    try {
      await authAPI.register(userData)
      return true
    } catch (error) {
      console.error('注册失败:', error)
      throw error
    }
  }

  /**
   * 获取当前用户信息
   * @throws {Error} 获取失败时抛出错误并执行登出操作
   */
  const fetchUser = async () => {
    try {
      const response = await authAPI.getMe()
      setUser(response)
    } catch (error) {
      console.error('获取用户信息失败:', error)
      logout()
    }
  }

  /**
   * 用户登出
   * 调用后端登出接口，清除 token、用户信息和购物车数量
   */
  const logout = async () => {
    try {
      await authAPI.logout()
    } catch (error) {
      console.error('登出失败:', error)
    } finally {
      setToken('')
      setUser(null)
      cartCount.value = 0
    }
  }

  /**
   * 初始化认证状态
   * 如果存在 token，则获取用户信息和购物车数量
   */
  const initAuth = async () => {
    if (token.value) {
      await fetchUser()
      await fetchCartCount()
    }
  }

  /**
   * 获取购物车商品数量
   */
  const fetchCartCount = async () => {
    try {
      const response = await cartAPI.getCart()
      setCartCount(response.length)
    } catch (error) {
      console.error('获取购物车数量失败:', error)
    }
  }

  return {
    token,
    user,
    cartCount,
    isAuthenticated,
    isAdmin,
    login,
    register,
    logout,
    fetchUser,
    fetchCartCount,
    initAuth,
    setCartCount
  }
})
