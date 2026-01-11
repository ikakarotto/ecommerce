<!--
  商品详情页面组件
  @description 展示单个商品的详细信息，支持添加到购物车
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="product-detail">
    <!-- 加载状态提示 -->
    <div v-if="loading" class="loading">加载中...</div>
    <!-- 错误信息提示 -->
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <!-- 商品详情内容 -->
    <div v-else-if="product" class="detail-container">
      <!-- 商品图片区域 -->
      <div class="product-image">
        <img v-if="product.image_url" :src="product.image_url" :alt="product.name" />
        <div v-else class="placeholder">暂无图片</div>
      </div>
      <!-- 商品信息区域 -->
      <div class="product-info">
        <h1>{{ product.name }}</h1>
        <p class="price">¥{{ product.price.toFixed(2) }}</p>
        <p class="stock">库存: {{ product.stock }}</p>
        <!-- 商品描述 -->
        <div class="description">
          <h3>商品描述</h3>
          <p>{{ product.description || '暂无描述' }}</p>
        </div>
        <!-- 操作按钮 -->
        <div class="actions">
          <!-- 加入购物车按钮（仅登录用户可见） -->
          <button
            v-if="isAuthenticated"
            @click="addToCart"
            class="btn btn-primary"
            :disabled="product.stock === 0 || !product.is_active"
          >
            {{ !product.is_active ? '已下架' : product.stock === 0 ? '已售罄' : '加入购物车' }}
          </button>
          <!-- 返回列表按钮 -->
          <router-link to="/products" class="btn btn-secondary">返回列表</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { productAPI, cartAPI } from '@/api'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// 商品详情数据
const product = ref(null)

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

// 计算属性：判断用户是否已登录
const isAuthenticated = computed(() => authStore.isAuthenticated)

/**
 * 获取商品详情
 * 从后端 API 获取指定 ID 的商品详细信息
 */
const fetchProduct = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await productAPI.getProduct(route.params.id)
    product.value = response
  } catch (err) {
    error.value = '加载商品详情失败，请稍后重试'
    console.error('加载商品详情失败:', err)
  } finally {
    loading.value = false
  }
}

/**
 * 添加商品到购物车
 * 将当前商品添加到用户的购物车中
 */
const addToCart = async () => {
  try {
    await cartAPI.addToCart({
      product_id: product.value.id,
      quantity: 1
    })
    // 重新获取购物车数量
    await authStore.fetchCartCount()
    alert('已添加到购物车')
  } catch (err) {
    alert('添加购物车失败: ' + (err.message || '未知错误'))
  }
}

// 组件挂载时获取商品详情
onMounted(() => {
  fetchProduct()
})
</script>

<style scoped>
/* 商品详情容器 */
.product-detail {
  padding: 20px 0;
}

/* 详情内容布局 */
.detail-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* 商品图片容器 */
.product-image {
  width: 100%;
  height: 400px;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  overflow: hidden;
}

/* 商品图片样式 */
.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* 占位符样式 */
.placeholder {
  color: #999;
  font-size: 16px;
}

/* 商品标题样式 */
.product-info h1 {
  font-size: 2rem;
  margin-bottom: 20px;
  color: #333;
}

/* 价格样式 */
.price {
  font-size: 2rem;
  color: #f44336;
  font-weight: bold;
  margin-bottom: 10px;
}

/* 库存样式 */
.stock {
  color: #666;
  font-size: 1.1rem;
  margin-bottom: 30px;
}

/* 商品描述区域 */
.description {
  margin-bottom: 30px;
  padding: 20px;
  background: #f9f9f9;
  border-radius: 8px;
}

/* 描述标题样式 */
.description h3 {
  font-size: 1.2rem;
  margin-bottom: 15px;
  color: #333;
}

/* 描述文本样式 */
.description p {
  color: #666;
  line-height: 1.8;
}

/* 操作按钮区域 */
.actions {
  display: flex;
  gap: 15px;
}

/* 操作按钮样式 */
.actions .btn {
  padding: 12px 30px;
  font-size: 16px;
}

/* 响应式布局：小屏幕设备 */
@media (max-width: 768px) {
  .detail-container {
    grid-template-columns: 1fr;
  }

  .product-image {
    height: 300px;
  }
}
</style>
