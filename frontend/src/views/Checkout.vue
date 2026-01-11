<!--
  结算页面组件
  @description 展示订单结算表单和订单摘要，支持提交订单
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="checkout">
    <h1>结算</h1>
    <!-- 加载状态提示 -->
    <div v-if="loading" class="loading">处理中...</div>
    <!-- 错误信息提示 -->
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <!-- 结算内容 -->
    <div v-else class="checkout-container">
      <!-- 结算表单区域 -->
      <div class="checkout-form">
        <div class="card">
          <h2>收货信息</h2>
          <form @submit.prevent="handleSubmit">
            <div class="form-group">
              <label>收货地址 *</label>
              <textarea
                v-model="form.shipping_address"
                required
                placeholder="请输入详细收货地址"
                rows="4"
              ></textarea>
            </div>
            <div class="form-group">
              <label>联系电话 *</label>
              <input
                v-model="form.contact_phone"
                type="tel"
                required
                placeholder="请输入联系电话"
              />
            </div>
            <button type="submit" class="btn btn-primary" :disabled="submitting">
              {{ submitting ? '提交中...' : '提交订单' }}
            </button>
          </form>
        </div>
      </div>
      <!-- 订单摘要区域 -->
          <div class="checkout-summary">
            <div class="card">
              <h2>订单摘要</h2>
              <!-- 空购物车状态 -->
              <div v-if="activeCartItems.length === 0" class="empty">购物车为空</div>
              <!-- 订单商品列表 -->
              <div v-else>
                <div v-for="item in activeCartItems" :key="item.id" class="summary-item">
                  <span>{{ item.product_name }} x {{ item.quantity }}</span>
                  <span>¥{{ item.subtotal.toFixed(2) }}</span>
                </div>
                <!-- 订单总计 -->
                <div class="summary-total">
                  <span>总金额:</span>
                  <span>¥{{ totalAmount.toFixed(2) }}</span>
                </div>
              </div>
            </div>
          </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { cartAPI, orderAPI } from '@/api'

const router = useRouter()

// 购物车商品列表
const cartItems = ref([])

// 表单数据：收货地址和联系电话
const form = ref({
  shipping_address: '',
  contact_phone: ''
})

// 加载状态
const loading = ref(false)

// 提交状态
const submitting = ref(false)

// 错误信息
const error = ref('')

// 计算属性：订单总金额
const totalAmount = computed(() => {
  return cartItems.value.reduce((sum, item) => sum + item.subtotal, 0)
})

// 计算属性：购物车商品（只包含选中的商品）
const activeCartItems = computed(() => {
  return cartItems.value
})

/**
 * 获取购物车列表
 * 从 sessionStorage 中获取用户在购物车页面选中的商品，如果没有选中商品则跳转到购物车页面
 */
const fetchCart = async () => {
  loading.value = true
  error.value = ''

  try {
    // 从 sessionStorage 中获取选中的商品
    const selectedItemsStr = sessionStorage.getItem('selectedCartItems')
    
    if (!selectedItemsStr) {
      // 如果没有选中的商品，跳转到购物车页面
      router.push('/cart')
      return
    }

    const selectedItems = JSON.parse(selectedItemsStr)
    
    if (selectedItems.length === 0) {
      // 如果选中的商品为空，跳转到购物车页面
      router.push('/cart')
      return
    }

    // 检查是否有已下架商品
    const hasInactive = selectedItems.some(item => !item.is_active)
    if (hasInactive) {
      alert('购物车中有已下架商品，无法结算。请删除这些商品后再结算。')
      router.push('/cart')
      return
    }

    cartItems.value = selectedItems
  } catch (err) {
    error.value = '加载购物车失败，请稍后重试'
    console.error('加载购物车失败:', err)
    router.push('/cart')
  } finally {
    loading.value = false
  }
}

/**
 * 提交订单
 * 根据购物车中的商品创建订单，成功后跳转到订单详情页
 */
const handleSubmit = async () => {
  submitting.value = true
  error.value = ''

  try {
    // 提取选中的购物车项ID列表
    const cartItemIds = cartItems.value.map(item => item.id)
    
    // 构建订单数据，包含收货信息和购物车项ID列表
    const orderData = {
      ...form.value,
      cart_item_ids: cartItemIds
    }
    
    const response = await orderAPI.createOrderFromCart(orderData)
    alert('订单创建成功！')
    // 跳转到订单详情页
    router.push(`/orders/${response.id}`)
  } catch (err) {
    error.value = '创建订单失败: ' + (err.message || '未知错误')
    console.error('创建订单失败:', err)
  } finally {
    submitting.value = false
  }
}

// 组件挂载时获取购物车列表
onMounted(() => {
  fetchCart()
})
</script>

<style scoped>
/* 页面标题样式 */
.checkout h1 {
  margin-bottom: 30px;
  color: #333;
}

/* 结算内容布局 */
.checkout-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
}

/* 表单和摘要标题样式 */
.checkout-form h2,
.checkout-summary h2 {
  margin-bottom: 20px;
  color: #333;
}

/* 订单摘要项样式 */
.summary-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #eee;
}

/* 移除最后一项的边框 */
.summary-item:last-child {
  border-bottom: none;
}

/* 订单总计样式 */
.summary-total {
  display: flex;
  justify-content: space-between;
  padding: 20px 0;
  border-top: 2px solid #eee;
  font-size: 1.3rem;
  font-weight: bold;
  color: #333;
  margin-top: 10px;
}

/* 空状态样式 */
.empty {
  text-align: center;
  padding: 40px 20px;
  color: #999;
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

/* 响应式布局：小屏幕设备 */
@media (max-width: 768px) {
  .checkout-container {
    grid-template-columns: 1fr;
  }
}
</style>
