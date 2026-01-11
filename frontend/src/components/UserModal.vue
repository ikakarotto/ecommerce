<!--
  用户模态框组件
  @description 用于编辑用户信息的模态框，支持用户名、邮箱、密码、角色和状态
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <!-- 模态框遮罩层：点击遮罩层关闭模态框 -->
  <div class="modal-overlay" @click="$emit('close')">
    <!-- 模态框内容区域：阻止点击事件冒泡 -->
    <div class="modal-content" @click.stop>
      <!-- 模态框头部：标题和关闭按钮 -->
      <div class="modal-header">
        <h2>编辑用户</h2>
        <button @click="$emit('close')" class="close-btn">&times;</button>
      </div>

      <!-- 用户表单 -->
      <form @submit.prevent="handleSubmit">
        <!-- 用户名输入框 -->
        <div class="form-group">
          <label>用户名 *</label>
          <input
            v-model="form.username"
            type="text"
            required
            placeholder="请输入用户名"
          />
        </div>

        <!-- 邮箱输入框 -->
        <div class="form-group">
          <label>邮箱 *</label>
          <input
            v-model="form.email"
            type="email"
            required
            placeholder="请输入邮箱"
          />
        </div>

        <!-- 密码输入框（可选） -->
        <div class="form-group">
          <label>密码</label>
          <input
            v-model="form.password"
            type="password"
            placeholder="留空表示不修改密码"
          />
          <small class="form-hint">留空表示不修改密码</small>
        </div>

        <!-- 用户角色选择 -->
        <div class="form-group">
          <label>用户角色 *</label>
          <div class="radio-group">
            <label class="radio-label">
              <input type="radio" v-model="form.role" value="user" />
              <span>普通用户</span>
            </label>
            <label class="radio-label">
              <input type="radio" v-model="form.role" value="admin" />
              <span>管理员</span>
            </label>
          </div>
        </div>

        <!-- 用户状态选择 -->
        <div class="form-group">
          <label>用户状态 *</label>
          <div class="radio-group">
            <label class="radio-label">
              <input type="radio" v-model="form.is_active" :value="true" />
              <span>正常</span>
            </label>
            <label class="radio-label">
              <input type="radio" v-model="form.is_active" :value="false" />
              <span>已禁用</span>
            </label>
          </div>
        </div>

        <!-- 模态框底部：取消和保存按钮 -->
        <div class="modal-footer">
          <button type="button" @click="$emit('close')" class="btn btn-secondary">
            取消
          </button>
          <button type="submit" class="btn btn-primary" :disabled="submitting">
            {{ submitting ? '保存中...' : '保存' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

// 组件属性定义
const props = defineProps({
  // 用户对象（编辑模式时传入）
  user: {
    type: Object,
    required: true
  }
})

// 组件事件定义
const emit = defineEmits(['close', 'save'])

// 响应式数据：用户表单数据
const form = ref({
  username: '',
  email: '',
  password: '',
  role: 'user',
  is_active: true
})

// 响应式数据：提交状态
const submitting = ref(false)

// 监听 user 属性变化，更新表单数据
watch(() => props.user, (newUser) => {
  if (newUser) {
    // 编辑模式：填充用户数据到表单
    form.value = {
      username: newUser.username,
      email: newUser.email,
      password: '',
      role: newUser.role || 'user',
      is_active: newUser.is_active
    }
  }
}, { immediate: true })

/**
 * 处理表单提交
 * 触发 save 事件，将表单数据传递给父组件
 */
const handleSubmit = async () => {
  submitting.value = true
  try {
    // 如果密码为空，则不包含密码字段
    const dataToSave = { ...form.value }
    if (!dataToSave.password) {
      delete dataToSave.password
    }
    emit('save', dataToSave)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
/* 模态框遮罩层样式：固定定位，半透明黑色背景 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

/* 模态框内容区域样式：白色背景，圆角，阴影 */
.modal-content {
  background: white;
  border-radius: 8px;
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 4px 20px rgba(0,0,0,0.15);
}

/* 模态框头部样式：标题和关闭按钮的容器 */
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #eee;
}

/* 模态框标题样式 */
.modal-header h2 {
  margin: 0;
  color: #333;
}

/* 关闭按钮样式 */
.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 关闭按钮悬停样式 */
.close-btn:hover {
  color: #333;
}

/* 表单容器样式 */
.modal-content form {
  padding: 20px;
}

/* 表单提示文字样式 */
.form-hint {
  display: block;
  margin-top: 5px;
  color: #999;
  font-size: 12px;
}

/* 模态框底部样式：按钮容器 */
.modal-footer {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

/* 模态框底部按钮样式 */
.modal-footer .btn {
  padding: 10px 20px;
}

/* 单选按钮组样式 */
.radio-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

/* 单选按钮标签样式 */
.radio-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #666;
  font-weight: normal;
}

/* 单选按钮样式 */
.radio-label input[type="radio"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
  accent-color: #4CAF50;
}
</style>
