<!--
  购物车页面组件
  @description 展示用户购物车中的商品，支持修改数量、删除商品、清空购物车和结算
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="cart">
    <h1>购物车</h1>
    <!-- 加载状态提示 -->
    <div v-if="loading" class="loading">加载中...</div>
    <!-- 错误信息提示 -->
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <!-- 空购物车状态 -->
    <div v-else-if="cartItems.length === 0" class="empty">
      <p>购物车为空</p>
      <router-link to="/products" class="btn btn-primary">去购物</router-link>
    </div>
    <!-- 购物车内容 -->
    <div v-else>
      <!-- 购物车商品列表 -->
      <div class="cart-items">
        <!-- 全选复选框 -->
        <div class="cart-header">
          <label class="checkbox-wrapper">
            <input type="checkbox" v-model="selectAll" @change="handleSelectAll" :disabled="hasInactiveItems" />
            <span class="checkbox-label">全选</span>
          </label>
          <span class="header-info">已选 {{ selectedCount }} 件商品</span>
        </div>
        <!-- 单个购物车项 -->
        <div v-for="item in cartItems" :key="item.id" class="cart-item" :class="{ 'item-inactive': !item.is_active }">
          <!-- 商品复选框 -->
          <div class="item-checkbox">
            <input type="checkbox" v-model="item.selected" @change="updateSelectAllState" :disabled="!item.is_active" />
          </div>
          <!-- 商品图片 -->
          <div class="item-image">
            <img v-if="item.image_url" :src="item.image_url" :alt="item.product_name" />
            <div v-else class="placeholder">暂无图片</div>
          </div>
          <!-- 商品信息 -->
          <div class="item-info">
            <h3>{{ item.product_name }}</h3>
            <p class="price">¥{{ item.product_price.toFixed(2) }}</p>
            <!-- 已下架标签 -->
            <span v-if="!item.is_active" class="badge badge-inactive">已下架</span>
            <span v-else-if="item.stock === 0" class="badge badge-out-of-stock">已售罄</span>
          </div>
          <!-- 商品数量控制 -->
          <div class="item-quantity">
            <button @click="updateQuantity(item, -1)" :disabled="item.quantity <= 1 || !item.is_active">-</button>
            <span>{{ item.quantity }}</span>
            <button @click="updateQuantity(item, 1)" :disabled="!item.is_active">+</button>
          </div>
          <!-- 商品小计 -->
          <div class="item-subtotal">
            <p>¥{{ item.subtotal.toFixed(2) }}</p>
          </div>
          <!-- 商品操作 -->
          <div class="item-actions">
            <button @click="removeItem(item.id)" class="btn btn-danger">删除</button>
          </div>
        </div>
      </div>
      <!-- 订单摘要 -->
      <div class="cart-summary">
        <div class="summary-card">
          <h3>订单摘要</h3>
          <!-- 已下架商品警告 -->
          <div v-if="hasInactiveItems" class="alert alert-warning">
            <p>购物车中有已下架商品，无法结算。请删除这些商品后再结算。</p>
          </div>
          <div class="summary-row">
            <span>商品总数:</span>
            <span>{{ totalItems }} 件</span>
          </div>
          <div class="summary-row total">
            <span>总金额:</span>
            <span>¥{{ totalAmount.toFixed(2) }}</span>
          </div>
          <div class="summary-actions">
            <button @click="clearCart" class="btn btn-secondary">清空购物车</button>
            <router-link 
              to="/checkout" 
              class="btn btn-primary"
              :class="{ 'btn-disabled': hasInactiveItems || totalItems === 0 }"
              :disabled="hasInactiveItems || totalItems === 0"
              @click.native.prevent="handleCheckout"
            >
              去结算
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { cartAPI } from '@/api'

const authStore = useAuthStore()

// 购物车商品列表
const cartItems = ref([])

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

// 全选状态
const selectAll = ref(false)

// 计算属性：已选中的商品数量
const selectedCount = computed(() => {
  return cartItems.value.filter(item => item.selected && item.is_active).reduce((sum, item) => sum + item.quantity, 0)
})

// 计算属性：购物车商品总数（只计算已激活的商品）
const totalItems = computed(() => {
  return cartItems.value.filter(item => item.is_active).reduce((sum, item) => sum + item.quantity, 0)
})

// 计算属性：购物车总金额（只计算已选中的商品）
const totalAmount = computed(() => {
  return cartItems.value.filter(item => item.selected && item.is_active).reduce((sum, item) => sum + item.product_price * item.quantity, 0)
})

// 计算属性：是否有已下架商品
const hasInactiveItems = computed(() => {
  return cartItems.value.some(item => !item.is_active)
})

/**
 * 获取购物车列表
 * 从后端 API 获取用户购物车中的所有商品
 */
const fetchCart = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await cartAPI.getCart()
    cartItems.value = response.map(item => ({
      ...item,
      selected: item.is_active
    }))
    // 更新购物车数量
    authStore.setCartCount(cartItems.value.length)
    // 更新全选状态
    updateSelectAllState()
  } catch (err) {
    error.value = '加载购物车失败，请稍后重试'
    console.error('加载购物车失败:', err)
  } finally {
    loading.value = false
  }
}

/**
 * 更新全选状态
 * 根据所有激活商品的选中状态更新全选复选框
 */
const updateSelectAllState = () => {
  const activeItems = cartItems.value.filter(item => item.is_active)
  if (activeItems.length === 0) {
    selectAll.value = false
    return
  }
  selectAll.value = activeItems.every(item => item.selected)
}

/**
 * 处理全选/取消全选
 * @param {Event} event - 复选框变更事件
 */
const handleSelectAll = (event) => {
  const checked = event.target.checked
  cartItems.value.forEach(item => {
    if (item.is_active) {
      item.selected = checked
    }
  })
}

/**
 * 更新购物车商品数量
 * @param {object} item - 购物车项
 * @param {number} delta - 数量变化值（-1 或 +1）
 */
const updateQuantity = async (item, delta) => {
  const newQuantity = item.quantity + delta
  if (newQuantity < 1) return

  try {
    await cartAPI.updateCartItem(item.id, { quantity: newQuantity })
    item.quantity = newQuantity
    // 重新计算小计
    item.subtotal = item.product_price * newQuantity
  } catch (err) {
    alert('更新数量失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 从购物车中删除商品
 * @param {number} itemId - 购物车项 ID
 */
const removeItem = async (itemId) => {
  if (!confirm('确定要删除这个商品吗？')) return

  try {
    await cartAPI.removeFromCart(itemId)
    cartItems.value = cartItems.value.filter(item => item.id !== itemId)
    // 更新购物车数量
    authStore.setCartCount(cartItems.value.length)
    // 更新全选状态
    updateSelectAllState()
  } catch (err) {
    alert('删除商品失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 清空购物车
 * 删除购物车中的所有商品
 */
const clearCart = async () => {
  if (!confirm('确定要清空购物车吗？')) return

  try {
    await cartAPI.clearCart()
    cartItems.value = []
    // 更新购物车数量
    authStore.setCartCount(0)
    // 更新全选状态
    selectAll.value = false
  } catch (err) {
    alert('清空购物车失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 处理结算操作
 * 检查是否有已下架商品或未选中商品，如果有则阻止结算
 */
const handleCheckout = () => {
  if (hasInactiveItems.value) {
    alert('购物车中有已下架商品，无法结算。请删除这些商品后再结算。')
    return
  }
  if (selectedCount.value === 0) {
    alert('请选择要结算的商品。')
    return
  }
  // 将选中的商品信息存储到 sessionStorage，供结算页面使用
  const selectedItems = cartItems.value.filter(item => item.selected && item.is_active)
  sessionStorage.setItem('selectedCartItems', JSON.stringify(selectedItems))
  // 跳转到结算页面
  window.location.href = '/checkout'
}

// 组件挂载时获取购物车列表
onMounted(() => {
  fetchCart()
})
</script>

<style scoped>
/* 页面标题样式 */
.cart h1 {
  margin-bottom: 30px;
  color: #333;
}

/* 购物车商品列表容器 */
.cart-items {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 20px;
}

/* 购物车头部（全选区域） */
.cart-header {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px 0;
  border-bottom: 2px solid #eee;
  margin-bottom: 15px;
}

/* 复选框包装器 */
.checkbox-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  user-select: none;
}

/* 复选框标签 */
.checkbox-label {
  font-weight: 500;
  color: #333;
}

/* 头部信息 */
.header-info {
  color: #666;
  font-size: 0.9rem;
}

/* 单个购物车项布局 */
.cart-item {
  display: grid;
  grid-template-columns: 40px 100px 2fr 1fr 1fr 100px;
  gap: 20px;
  align-items: center;
  padding: 20px 0;
  border-bottom: 1px solid #eee;
  transition: opacity 0.3s ease;
}

/* 商品复选框 */
.item-checkbox {
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 复选框样式 */
.item-checkbox input[type="checkbox"],
.cart-header input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

/* 禁用状态的复选框 */
.item-checkbox input[type="checkbox"]:disabled,
.cart-header input[type="checkbox"]:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

/* 已下架商品样式 */
.cart-item.item-inactive {
  opacity: 0.5;
  background: #f9f9f9;
}

/* 移除最后一项的边框 */
.cart-item:last-child {
  border-bottom: none;
}

/* 商品图片容器 */
.item-image {
  width: 100px;
  height: 100px;
  background: #f5f5f5;
  border-radius: 4px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 商品图片样式 */
.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* 占位符样式 */
.placeholder {
  color: #999;
  font-size: 12px;
}

/* 商品名称样式 */
.item-info h3 {
  font-size: 1rem;
  margin-bottom: 5px;
  color: #333;
}

/* 价格样式 */
.price {
  color: #f44336;
  font-weight: bold;
  font-size: 1.1rem;
}

/* 标签样式 */
.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: 500;
  margin-top: 5px;
}

/* 已下架标签 */
.badge-inactive {
  background: #9e9e9e;
  color: white;
}

/* 已售罄标签 */
.badge-out-of-stock {
  background: #f44336;
  color: white;
}

/* 商品数量控制区域 */
.item-quantity {
  display: flex;
  align-items: center;
  gap: 10px;
}

/* 数量控制按钮样式 */
.item-quantity button {
  width: 30px;
  height: 30px;
  border: 1px solid #ddd;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 数量按钮悬停效果 */
.item-quantity button:hover:not(:disabled) {
  background: #f5f5f5;
}

/* 禁用状态按钮样式 */
.item-quantity button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 数量显示样式 */
.item-quantity span {
  min-width: 30px;
  text-align: center;
  font-weight: 500;
}

/* 商品小计样式 */
.item-subtotal p {
  font-weight: bold;
  font-size: 1.2rem;
  color: #f44336;
}

/* 删除按钮样式 */
.item-actions .btn {
  padding: 6px 12px;
  font-size: 12px;
}

/* 订单摘要容器 */
.cart-summary {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* 摘要卡片标题 */
.summary-card h3 {
  margin-bottom: 20px;
  color: #333;
}

/* 摘要行样式 */
.summary-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 15px;
  color: #666;
}

/* 总计行样式 */
.summary-row.total {
  font-size: 1.3rem;
  font-weight: bold;
  color: #333;
  padding-top: 15px;
  border-top: 2px solid #eee;
  margin-top: 15px;
}

/* 摘要操作按钮区域 */
.summary-actions {
  display: flex;
  gap: 15px;
  margin-top: 25px;
}

/* 摘要操作按钮样式 */
.summary-actions .btn {
  flex: 1;
  padding: 12px;
}

/* 空购物车状态样式 */
.empty {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

/* 空购物车提示文本 */
.empty p {
  font-size: 1.2rem;
  margin-bottom: 20px;
}

/* 警告提示样式 */
.alert-warning {
  background: #fff3cd;
  border: 1px solid #ffc107;
  border-radius: 4px;
  padding: 12px 16px;
  margin-bottom: 15px;
  color: #856404;
}

.alert-warning p {
  margin: 0;
  font-size: 0.9rem;
}

/* 禁用按钮样式 */
.btn-disabled {
  opacity: 0.5;
  cursor: not-allowed;
  pointer-events: none;
}

/* 响应式布局：小屏幕设备 */
@media (max-width: 768px) {
  .cart-item {
    grid-template-columns: 1fr;
    gap: 15px;
    text-align: center;
  }

  .item-image {
    margin: 0 auto;
  }

  .item-quantity {
    justify-content: center;
  }

  .item-checkbox {
    justify-content: center;
  }

  .cart-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
</style>
