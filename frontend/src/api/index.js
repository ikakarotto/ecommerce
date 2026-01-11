/**
 * API 接口封装文件
 * @description 封装所有后端 API 接口调用，按功能模块分组
 * @author DevOps Team
 * @created 2025-01-10
 */

import api from '@/utils/api'

/**
 * 认证相关 API
 */
export const authAPI = {
  /**
   * 用户注册
   * @param {object} data - 注册数据 {username, password, email, invite_code}
   * @returns {Promise} 注册结果
   */
  register: (data) => api.post('/auth/register', data),

  /**
   * 用户登录
   * @param {object} data - 登录凭证 {username, password}
   * @returns {Promise} 登录结果，包含 access_token
   */
  login: (data) => {
    const formData = new FormData()
    formData.append('username', data.username)
    formData.append('password', data.password)
    return api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 获取当前用户信息
   * @returns {Promise} 用户信息
   */
  getMe: () => api.get('/auth/me'),

  /**
   * 用户登出
   * @returns {Promise} 登出结果
   */
  logout: () => api.post('/auth/logout'),

  /**
   * 获取所有用户列表（管理员）
   * @returns {Promise} 用户列表
   */
  getUsers: () => api.get('/auth/users'),

  /**
   * 获取指定用户信息（管理员）
   * @param {number} id - 用户 ID
   * @returns {Promise} 用户信息
   */
  getUser: (id) => api.get(`/auth/users/${id}`),

  /**
   * 更新用户信息（管理员）
   * @param {number} id - 用户 ID
   * @param {object} data - 更新数据 {username, email, password, is_admin, is_active}
   * @returns {Promise} 更新后的用户信息
   */
  updateUser: (id, data) => api.put(`/auth/users/${id}`, data),

  /**
   * 删除用户（管理员）
   * @param {number} id - 用户 ID
   * @returns {Promise} 删除结果
   */
  deleteUser: (id) => api.delete(`/auth/users/${id}`)
}

/**
 * 商品相关 API
 */
export const productAPI = {
  /**
   * 获取商品列表
   * @param {object} params - 查询参数 {active_only, page, page_size}
   * @returns {Promise} 商品列表
   */
  getProducts: (params) => api.get('/products', { params }),

  /**
   * 获取单个商品详情
   * @param {number} id - 商品 ID
   * @returns {Promise} 商品详情
   */
  getProduct: (id) => api.get(`/products/${id}`),

  /**
   * 创建新商品（管理员）
   * @param {object} data - 商品数据 {name, description, price, stock, is_active}
   * @returns {Promise} 创建的商品
   */
  createProduct: (data) => api.post('/products', data),

  /**
   * 更新商品信息（管理员）
   * @param {number} id - 商品 ID
   * @param {object} data - 更新的商品数据
   * @returns {Promise} 更新后的商品
   */
  updateProduct: (id, data) => api.put(`/products/${id}`, data),

  /**
   * 删除商品（管理员）
   * @param {number} id - 商品 ID
   * @returns {Promise} 删除结果
   */
  deleteProduct: (id) => api.delete(`/products/${id}`)
}

/**
 * 购物车相关 API
 */
export const cartAPI = {
  /**
   * 获取购物车内容
   * @returns {Promise} 购物车商品列表
   */
  getCart: () => api.get('/cart'),

  /**
   * 添加商品到购物车
   * @param {object} data - 购物车项数据 {product_id, quantity}
   * @returns {Promise} 添加的购物车项
   */
  addToCart: (data) => api.post('/cart', data),

  /**
   * 更新购物车商品数量
   * @param {number} id - 购物车项 ID
   * @param {object} data - 更新数据 {quantity}
   * @returns {Promise} 更新后的购物车项
   */
  updateCartItem: (id, data) => api.put(`/cart/${id}`, data),

  /**
   * 从购物车移除商品
   * @param {number} id - 购物车项 ID
   * @returns {Promise} 删除结果
   */
  removeFromCart: (id) => api.delete(`/cart/${id}`),

  /**
   * 清空购物车
   * @returns {Promise} 清空结果
   */
  clearCart: () => api.delete('/cart')
}

/**
 * 订单相关 API
 */
export const orderAPI = {
  /**
   * 获取当前用户的订单列表
   * @param {object} params - 查询参数 {page, page_size}
   * @returns {Promise} 订单列表
   */
  getOrders: (params) => api.get('/orders', { params }),

  /**
   * 获取单个订单详情
   * @param {number} id - 订单 ID
   * @returns {Promise} 订单详情
   */
  getOrder: (id) => api.get(`/orders/${id}`),

  /**
   * 从购物车创建订单
   * @param {object} data - 订单数据 {shipping_address, contact_phone, cart_item_ids}
   * @returns {Promise} 创建的订单
   */
  createOrderFromCart: (data) => api.post('/orders', data),

  /**
   * 更新订单状态（管理员）
   * @param {number} id - 订单 ID
   * @param {object} data - 状态数据 {status}
   * @returns {Promise} 更新后的订单
   */
  updateOrderStatus: (id, data) => api.put(`/orders/${id}/status`, data),

  /**
   * 取消订单
   * @param {number} id - 订单 ID
   * @returns {Promise} 取消结果
   */
  cancelOrder: (id) => api.post(`/orders/${id}/cancel`),

  /**
   * 获取所有订单（管理员）
   * @param {object} params - 查询参数 {page, page_size}
   * @returns {Promise} 所有订单列表
   */
  getAllOrders: (params) => api.get('/orders/admin/all', { params })
}
