<!--
  商品模态框组件
  @description 用于添加和编辑商品的模态框，支持商品名称、描述、价格、库存、图片和上架状态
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
        <h2>{{ product ? '编辑商品' : '添加商品' }}</h2>
        <button @click="$emit('close')" class="close-btn">&times;</button>
      </div>

      <!-- 商品表单 -->
      <form @submit.prevent="handleSubmit">
        <!-- 商品名称输入框 -->
        <div class="form-group">
          <label>商品名称 *</label>
          <input
            v-model="form.name"
            type="text"
            required
            placeholder="请输入商品名称"
          />
        </div>

        <!-- 商品描述输入框 -->
        <div class="form-group">
          <label>商品描述</label>
          <textarea
            v-model="form.description"
            placeholder="请输入商品描述"
            rows="4"
          ></textarea>
        </div>

        <!-- 商品价格输入框 -->
        <div class="form-group">
          <label>商品价格 *</label>
          <input
            v-model="form.price"
            type="number"
            step="0.01"
            min="0"
            required
            placeholder="请输入商品价格"
          />
        </div>

        <!-- 库存数量输入框 -->
        <div class="form-group">
          <label>库存数量 *</label>
          <input
            v-model="form.stock"
            type="number"
            min="0"
            required
            placeholder="请输入库存数量"
          />
        </div>

        <!-- 商品图片URL输入框 -->
        <div class="form-group">
          <label>商品图片URL</label>
          <input
            v-model="form.image_url"
            type="url"
            placeholder="请输入商品图片URL"
          />
        </div>

        <!-- 商品上架状态复选框 -->
        <div class="form-group checkbox-group">
          <label>上架商品</label>
          <div class="checkbox-wrapper">
            <input type="checkbox" v-model="form.is_active" id="is_active" />
            <label for="is_active" class="checkbox-label">启用上架</label>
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
  // 商品对象（编辑模式时传入，新增模式时为 null）
  product: {
    type: Object,
    default: null
  }
})

// 组件事件定义
const emit = defineEmits(['close', 'save'])

// 响应式数据：商品表单数据
const form = ref({
  name: '',
  description: '',
  price: 0,
  stock: 0,
  image_url: '',
  is_active: true
})

// 响应式数据：提交状态
const submitting = ref(false)

// 监听 product 属性变化，更新表单数据
watch(() => props.product, (newProduct) => {
  if (newProduct) {
    // 编辑模式：填充商品数据到表单
    form.value = {
      name: newProduct.name,
      description: newProduct.description || '',
      price: newProduct.price,
      stock: newProduct.stock,
      image_url: newProduct.image_url || '',
      is_active: newProduct.is_active
    }
  } else {
    // 新增模式：重置表单为默认值
    form.value = {
      name: '',
      description: '',
      price: 0,
      stock: 0,
      image_url: '',
      is_active: true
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
    emit('save', form.value)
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

/* 复选框组样式 */
.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 复选框包装器样式 */
.checkbox-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 复选框标签样式 */
.checkbox-label {
  margin: 0;
  cursor: pointer;
  color: #666;
  font-weight: normal;
}

/* 复选框样式 */
.checkbox-group input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
  accent-color: #4CAF50;
}
</style>
