/**
 * Vue 应用程序入口文件
 * @description 初始化 Vue 应用，配置 Pinia 状态管理和 Vue Router 路由
 * @author DevOps Team
 * @created 2025-01-10
 */

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './style.css'

// 创建 Vue 应用实例
const app = createApp(App)

// 创建 Pinia 状态管理实例
const pinia = createPinia()

// 注册插件
app.use(pinia)
app.use(router)

// 挂载应用到 DOM
app.mount('#app')
