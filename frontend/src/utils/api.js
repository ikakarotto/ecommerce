/**
 * Axios 实例配置文件
 * @description 配置 Axios 实例、请求/响应拦截器，统一处理 API 调用
 * @author DevOps Team
 * @created 2025-01-10
 */

import axios from 'axios'

// 创建 Axios 实例
const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器：自动添加 JWT token 到请求头
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器：统一处理后端返回的统一响应格式
api.interceptors.response.use(
  (response) => {
    const { code, message, data, meta } = response.data
    
    // 处理 204 No Content 响应（删除操作成功）
    if (response.status === 204) {
      return null
    }
    
    // 处理成功响应（200, 201）
    if (code === 200 || code === 201) {
      // 如果有元数据（如分页信息），返回 data 和 meta
      if (meta) {
        return { data, meta }
      }
      // 否则只返回 data
      return data
    }
    
    // 其他状态码视为错误
    return Promise.reject(new Error(message || '请求失败'))
  },
  (error) => {
    // 处理 401 未授权错误，清除 token 并跳转到登录页
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    
    // 处理后端返回的错误响应
    if (error.response?.data) {
      const { code, message, data } = error.response.data
      // 优先使用 data.detail 中的详细信息（如库存不足等业务错误）
      if (data?.detail) {
        return Promise.reject(new Error(data.detail))
      }
      // 否则使用 message
      return Promise.reject(new Error(message || '请求失败'))
    }
    
    // 其他错误直接抛出
    return Promise.reject(error)
  }
)

export default api
