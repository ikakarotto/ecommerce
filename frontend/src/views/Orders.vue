<!--
  订单列表页面组件
  @description 展示用户的所有订单，支持查看详情和取消订单
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="orders">
    <h1>我的订单</h1>
    <!-- 加载状态提示 -->
    <div v-if="loading" class="loading">加载中...</div>
    <!-- 错误信息提示 -->
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <!-- 空订单状态 -->
    <div v-else-if="orders.length === 0" class="empty">
      <p>暂无订单</p>
      <router-link to="/products" class="btn btn-primary">去购物</router-link>
    </div>
    <!-- 订单列表 -->
    <div v-else class="orders-list">
      <!-- 单个订单卡片 -->
      <div v-for="order in orders" :key="order.id" class="order-card">
        <!-- 订单头部：订单号、日期和状态 -->
        <div class="order-header">
          <div class="order-info">
            <span class="order-id">订单号: #{{ order.id }}</span>
            <span class="order-date">{{ formatDate(order.created_at) }}</span>
          </div>
          <div class="order-status" :class="getStatusClass(order.status)">
            {{ getStatusText(order.status) }}
          </div>
        </div>
        <!-- 订单商品列表 -->
        <div class="order-items">
          <div v-for="item in order.items" :key="item.id" class="order-item">
            <span class="item-name">{{ item.product_name }}</span>
            <span class="item-quantity">x {{ item.quantity }}</span>
            <span class="item-price">¥{{ item.subtotal.toFixed(2) }}</span>
          </div>
        </div>
        <!-- 订单底部：总金额和操作按钮 -->
        <div class="order-footer">
          <div class="order-total">
            <span>总金额:</span>
            <span>¥{{ order.total_amount.toFixed(2) }}</span>
          </div>
          <div class="order-actions">
            <router-link :to="`/orders/${order.id}`" class="btn btn-secondary">
              查看详情
            </router-link>
            <!-- 取消订单按钮（仅待支付订单可见） -->
            <button
              v-if="order.status === 'pending'"
              @click="cancelOrder(order.id)"
              class="btn btn-danger"
            >
              取消订单
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { orderAPI } from '@/api'

// 订单列表数据
const orders = ref([])

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

/**
 * 获取订单列表
 * 从后端 API 获取用户的所有订单
 */
const fetchOrders = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await orderAPI.getOrders()
    orders.value = response.data
  } catch (err) {
    error.value = '加载订单失败，请稍后重试'
    console.error('加载订单失败:', err)
  } finally {
    loading.value = false
  }
}

/**
 * 取消订单
 * @param {number} orderId - 要取消的订单 ID
 */
const cancelOrder = async (orderId) => {
  if (!confirm('确定要取消这个订单吗？')) return

  try {
    await orderAPI.cancelOrder(orderId)
    // 更新本地订单状态
    const order = orders.value.find(o => o.id === orderId)
    if (order) {
      order.status = 'cancelled'
    }
    alert('订单已取消')
  } catch (err) {
    alert('取消订单失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 格式化日期时间
 * @param {string} dateString - ISO 格式的日期字符串
 * @returns {string} 格式化后的日期时间字符串
 */
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

/**
 * 获取订单状态文本
 * @param {string} status - 订单状态码
 * @returns {string} 订单状态文本
 */
const getStatusText = (status) => {
  const statusMap = {
    pending: '待支付',
    paid: '已支付',
    shipped: '已发货',
    delivered: '已送达',
    cancelled: '已取消'
  }
  return statusMap[status] || status
}

/**
 * 获取订单状态对应的 CSS 类名
 * @param {string} status - 订单状态码
 * @returns {string} 状态对应的 CSS 类名
 */
const getStatusClass = (status) => {
  const classMap = {
    pending: 'status-pending',
    paid: 'status-paid',
    shipped: 'status-shipped',
    delivered: 'status-delivered',
    cancelled: 'status-cancelled'
  }
  return classMap[status] || ''
}

// 组件挂载时获取订单列表
onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
/* 页面标题样式 */
.orders h1 {
  margin-bottom: 30px;
  color: #333;
}

/* 订单列表容器 */
.orders-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 订单卡片样式 */
.order-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* 订单头部样式 */
.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
  margin-bottom: 15px;
}

/* 订单信息区域 */
.order-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

/* 订单号样式 */
.order-id {
  font-weight: bold;
  color: #333;
}

/* 订单日期样式 */
.order-date {
  color: #999;
  font-size: 0.9rem;
}

/* 订单状态标签样式 */
.order-status {
  padding: 6px 12px;
  border-radius: 4px;
  font-weight: 500;
  font-size: 0.9rem;
}

/* 待支付状态样式 */
.status-pending {
  background: #fff3e0;
  color: #e65100;
}

/* 已支付状态样式 */
.status-paid {
  background: #e3f2fd;
  color: #1565c0;
}

/* 已发货状态样式 */
.status-shipped {
  background: #e8f5e9;
  color: #2e7d32;
}

/* 已送达状态样式 */
.status-delivered {
  background: #f3e5f5;
  color: #7b1fa2;
}

/* 已取消状态样式 */
.status-cancelled {
  background: #ffebee;
  color: #c62828;
}

/* 订单商品列表容器 */
.order-items {
  margin-bottom: 15px;
}

/* 订单商品项样式 */
.order-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #f5f5f5;
}

/* 移除最后一项的边框 */
.order-item:last-child {
  border-bottom: none;
}

/* 商品名称样式 */
.item-name {
  flex: 1;
  color: #333;
}

/* 商品数量样式 */
.item-quantity {
  color: #666;
  margin: 0 20px;
}

/* 商品小计样式 */
.item-price {
  font-weight: bold;
  color: #f44336;
}

/* 订单底部样式 */
.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

/* 订单总金额样式 */
.order-total {
  display: flex;
  gap: 10px;
  font-size: 1.2rem;
  font-weight: bold;
  color: #333;
}

/* 订单操作按钮区域 */
.order-actions {
  display: flex;
  gap: 10px;
}

/* 订单操作按钮样式 */
.order-actions .btn {
  padding: 8px 16px;
  font-size: 14px;
}

/* 空状态样式 */
.empty {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

/* 空状态提示文本 */
.empty p {
  font-size: 1.2rem;
  margin-bottom: 20px;
}
</style>
