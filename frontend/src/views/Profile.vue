<!--
  用户信息页面组件
  @description 展示当前登录用户的详细信息
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="profile">
    <h1>个人信息</h1>
    <!-- 加载状态提示 -->
    <div v-if="loading" class="loading">加载中...</div>
    <!-- 错误信息提示 -->
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <!-- 用户信息内容 -->
    <div v-else-if="user" class="profile-container">
      <div class="card">
        <h2>基本信息</h2>
        <div class="info-group">
          <label>用户名:</label>
          <span>{{ user.username || '-' }}</span>
        </div>
        <div class="info-group">
          <label>邮箱:</label>
          <span>{{ user.email || '-' }}</span>
        </div>
        <div class="info-group">
          <label>角色:</label>
          <span class="role-badge" :class="user.role === 'admin' ? 'role-admin' : 'role-user'">
            {{ user.role === 'admin' ? '管理员' : '普通用户' }}
          </span>
        </div>
        <div class="info-group">
          <label>账号状态:</label>
          <span class="status-badge" :class="user.is_active ? 'status-active' : 'status-inactive'">
            {{ user.is_active ? '正常' : '已禁用' }}
          </span>
        </div>
        <div class="info-group">
          <label>最后登录:</label>
          <span>{{ formatDate(user.last_login_at) }}</span>
        </div>
        <div class="info-group">
          <label>最后登出:</label>
          <span>{{ formatDate(user.last_logout_at) }}</span>
        </div>
        <div class="info-group">
          <label>注册时间:</label>
          <span>{{ formatDate(user.created_at) }}</span>
        </div>
        <div class="info-group">
          <label>最后更新:</label>
          <span>{{ formatDate(user.updated_at) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// 用户信息
const user = ref(null)

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

/**
 * 格式化日期时间
 * @param {string} dateString - 日期字符串
 * @returns {string} 格式化后的日期时间
 */
const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

/**
 * 获取用户信息
 */
const fetchUserInfo = async () => {
  loading.value = true
  error.value = ''

  try {
    user.value = authStore.user
  } catch (err) {
    error.value = '加载用户信息失败，请稍后重试'
    console.error('加载用户信息失败:', err)
  } finally {
    loading.value = false
  }
}

// 组件挂载时获取用户信息
onMounted(() => {
  fetchUserInfo()
})
</script>

<style scoped>
/* 页面标题样式 */
.profile h1 {
  margin-bottom: 30px;
  color: #333;
}

/* 信息组样式 */
.info-group {
  display: flex;
  padding: 15px 0;
  border-bottom: 1px solid #eee;
}

.info-group:last-child {
  border-bottom: none;
}

.info-group label {
  width: 120px;
  font-weight: 500;
  color: #666;
  flex-shrink: 0;
}

.info-group span {
  color: #333;
  flex: 1;
}

/* 角色标签样式 */
.role-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 500;
}

.role-admin {
  background-color: #e3f2fd;
  color: #1976d2;
}

.role-user {
  background-color: #f5f5f5;
  color: #666;
}

/* 状态标签样式 */
.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 500;
}

.status-active {
  background-color: #e8f5e9;
  color: #2e7d32;
}

.status-inactive {
  background-color: #ffebee;
  color: #c62828;
}

/* 加载状态样式 */
.loading {
  text-align: center;
  padding: 20px;
  color: #666;
}
</style>
