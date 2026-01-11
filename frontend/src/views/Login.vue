<template>
  <div class="login-container">
    <div class="login-card">
      <h2>用户登录</h2>
      <!-- 错误提示信息 -->
      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <!-- 登录表单 -->
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>用户名/邮箱</label>
          <input
            v-model="form.username"
            type="text"
            required
            placeholder="请输入用户名或邮箱"
          />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input
            v-model="form.password"
            type="password"
            required
            placeholder="请输入密码"
          />
        </div>
        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>
      <p class="register-link">
        还没有账号？<router-link to="/register">立即注册</router-link>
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

// 表单数据：用户名/邮箱和密码
const form = ref({
  username: '',
  password: ''
})

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

/**
 * 处理登录提交
 * 调用 authStore.login 进行登录，支持用户名或邮箱登录，成功后跳转到首页
 */
const handleLogin = async () => {
  loading.value = true
  error.value = ''

  try {
    await authStore.login(form.value)
    router.push('/')
  } catch (err) {
    error.value = err.message || '登录失败，请检查用户名/邮箱和密码'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 登录容器样式 */
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}

/* 登录卡片样式 */
.login-card {
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 400px;
}

.login-card h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

/* 注册链接样式 */
.register-link {
  text-align: center;
  margin-top: 20px;
  color: #666;
}

.register-link a {
  color: #4CAF50;
  text-decoration: none;
  font-weight: 500;
}

.register-link a:hover {
  text-decoration: underline;
}
</style>
