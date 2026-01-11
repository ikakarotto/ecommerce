<!--
  商品列表页面组件
  @description 展示所有可用商品，支持查看商品详情和添加到购物车
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="products">
    <h1>商品列表</h1>
    <!-- 加载状态提示 -->
    <div v-if="loading" class="loading">加载中...</div>
    <!-- 错误信息提示 -->
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <!-- 空状态提示 -->
    <div v-else-if="products.length === 0" class="empty">暂无商品</div>
    <!-- 商品网格列表 -->
    <div v-else class="products-grid">
      <!-- 单个商品卡片 -->
      <div v-for="product in products" :key="product.id" class="product-card">
        <!-- 商品图片区域 -->
        <div class="product-image">
          <img v-if="product.image_url" :src="product.image_url" :alt="product.name" />
          <div v-else class="placeholder">暂无图片</div>
        </div>
        <!-- 商品信息区域 -->
        <div class="product-info">
          <h3>{{ product.name }}</h3>
          <p class="price">¥{{ product.price.toFixed(2) }}</p>
          <p class="stock">库存: {{ product.stock }}</p>
          <!-- 商品操作按钮 -->
          <div class="product-actions">
            <!-- 查看详情按钮 -->
            <router-link :to="`/products/${product.id}`" class="btn btn-secondary">
              查看详情
            </router-link>
            <!-- 加入购物车按钮（仅登录用户可见） -->
            <button
              v-if="isAuthenticated"
              @click="addToCart(product)"
              class="btn"
              :class="{
                'btn-primary': product.stock > 0 && product.is_active,
                'btn-out-of-stock': product.stock === 0 && product.is_active,
                'btn-inactive': !product.is_active
              }"
              :disabled="product.stock === 0 || !product.is_active"
            >
              {{ !product.is_active ? '已下架' : product.stock === 0 ? '已售罄' : '加入购物车' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { productAPI, cartAPI } from '@/api'

const authStore = useAuthStore()

// 商品列表数据
const products = ref([])

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

// 计算属性：判断用户是否已登录
const isAuthenticated = computed(() => authStore.isAuthenticated)

/**
 * 获取商品列表
 * 从后端 API 获取所有激活的商品
 */
const fetchProducts = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await productAPI.getProducts({ active_only: true })
    products.value = response
  } catch (err) {
    error.value = '加载商品失败，请稍后重试'
    console.error('加载商品失败:', err)
  } finally {
    loading.value = false
  }
}

/**
 * 添加商品到购物车
 * @param {object} product - 要添加的商品对象
 */
const addToCart = async (product) => {
  try {
    await cartAPI.addToCart({
      product_id: product.id,
      quantity: 1
    })
    // 重新获取购物车数量
    await authStore.fetchCartCount()
    alert('已添加到购物车')
  } catch (err) {
    alert('添加购物车失败: ' + (err.message || '未知错误'))
  }
}

// 组件挂载时获取商品列表
onMounted(() => {
  fetchProducts()
})
</script>

<style scoped>
/* 页面标题样式 */
.products h1 {
  margin-bottom: 30px;
  color: #333;
}

/* 商品网格布局 */
.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 25px;
}

/* 商品卡片样式 */
.product-card {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.3s, box-shadow 0.3s;
}

/* 商品卡片悬停效果 */
.product-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

/* 商品图片容器 */
.product-image {
  width: 100%;
  height: 200px;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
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
  font-size: 14px;
}

/* 商品信息区域 */
.product-info {
  padding: 20px;
}

/* 商品名称样式 */
.product-info h3 {
  font-size: 1.1rem;
  margin-bottom: 10px;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 价格样式 */
.price {
  font-size: 1.3rem;
  color: #f44336;
  font-weight: bold;
  margin-bottom: 5px;
}

/* 库存样式 */
.stock {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 15px;
}

/* 商品操作按钮区域 */
.product-actions {
  display: flex;
  gap: 10px;
}

/* 商品操作按钮样式 */
.product-actions .btn {
  flex: 1;
  padding: 8px 12px;
  font-size: 13px;
}

/* 已售罄按钮样式 */
.btn-out-of-stock {
  background-color: #f44336;
  color: white;
}

.btn-out-of-stock:hover {
  background-color: #da190b;
}

/* 已下架按钮样式 */
.btn-inactive {
  background-color: #9e9e9e;
  color: white;
}

.btn-inactive:hover {
  background-color: #757575;
}

/* 空状态样式 */
.empty {
  text-align: center;
  padding: 60px 20px;
  color: #999;
  font-size: 1.1rem;
}
</style>
