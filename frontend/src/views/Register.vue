<template>
  <div class="register-container">
    <div class="register-card">
      <h2>用户注册</h2>
      <!-- 错误提示信息 -->
      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <!-- 注册表单 -->
      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label>用户名</label>
          <input
            v-model="form.username"
            type="text"
            required
            placeholder="请输入用户名"
          />
        </div>
        <div class="form-group">
          <label>邮箱</label>
          <input
            v-model="form.email"
            type="email"
            required
            placeholder="请输入邮箱"
          />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input
            v-model="form.password"
            type="password"
            required
            placeholder="请输入密码（至少6位）"
            minlength="6"
          />
        </div>
        <div class="form-group">
          <label>确认密码</label>
          <input
            v-model="form.confirmPassword"
            type="password"
            required
            placeholder="请再次输入密码"
            minlength="6"
          />
        </div>
        <div class="form-group">
          <label>邀请码</label>
          <input
            v-model="form.inviteCode"
            type="text"
            required
            placeholder="请输入邀请码"
          />
        </div>
        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? '注册中...' : '注册' }}
        </button>
      </form>
      <p class="login-link">
        已有账号？<router-link to="/login">立即登录</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// 表单数据：用户名、邮箱、密码、确认密码和邀请码
const form = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  inviteCode: ''
})

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

/**
 * 处理注册提交
 * 验证密码一致性，调用 authStore.register 进行注册，成功后跳转到登录页
 */
const handleRegister = async () => {
  loading.value = true
  error.value = ''

  // 验证密码是否一致
  if (form.value.password !== form.value.confirmPassword) {
    error.value = '两次输入的密码不一致'
    loading.value = false
    return
  }

  try {
    await authStore.register({
      username: form.value.username,
      email: form.value.email,
      password: form.value.password,
      invite_code: form.value.inviteCode
    })
    router.push('/login')
  } catch (err) {
    error.value = err.message || '注册失败，请稍后重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 注册容器样式 */
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}

/* 注册卡片样式 */
.register-card {
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 400px;
}

.register-card h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

/* 登录链接样式 */
.login-link {
  text-align: center;
  margin-top: 20px;
  color: #666;
}

.login-link a {
  color: #4CAF50;
  text-decoration: none;
  font-weight: 500;
}

.login-link a:hover {
  text-decoration: underline;
}
</style>
