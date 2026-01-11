<!--
  订单详情页面组件
  @description 展示订单的详细信息，包括订单信息、商品列表和操作按钮
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="order-detail">
    <h1>订单详情</h1>
    <!-- 加载状态提示 -->
    <div v-if="loading" class="loading">加载中...</div>
    <!-- 错误信息提示 -->
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <!-- 订单详情内容 -->
    <div v-else-if="order" class="detail-container">
      <!-- 订单信息卡片 -->
      <div class="order-info-card card">
        <h2>订单信息</h2>
        <div class="info-row">
          <span>订单号:</span>
          <span>#{{ order.id }}</span>
        </div>
        <div class="info-row">
          <span>下单时间:</span>
          <span>{{ formatDate(order.created_at) }}</span>
        </div>
        <div class="info-row">
          <span>订单状态:</span>
          <span class="order-status" :class="getStatusClass(order.status)">
            {{ getStatusText(order.status) }}
          </span>
        </div>
        <div class="info-row">
          <span>收货地址:</span>
          <span>{{ order.shipping_address }}</span>
        </div>
        <div class="info-row">
          <span>联系电话:</span>
          <span>{{ order.contact_phone }}</span>
        </div>
      </div>

      <!-- 商品列表卡片 -->
      <div class="order-items-card card">
        <h2>商品列表</h2>
        <div class="items-list">
          <div v-for="item in order.items" :key="item.id" class="item-row">
            <div class="item-info">
              <h3>{{ item.product_name }}</h3>
              <p>单价: ¥{{ item.unit_price.toFixed(2) }}</p>
            </div>
            <div class="item-details">
              <span class="quantity">x {{ item.quantity }}</span>
              <span class="subtotal">¥{{ item.subtotal.toFixed(2) }}</span>
            </div>
          </div>
        </div>
        <!-- 订单总金额 -->
        <div class="total-row">
          <span>订单总金额:</span>
          <span class="total-amount">¥{{ order.total_amount.toFixed(2) }}</span>
        </div>
      </div>

      <!-- 订单操作卡片 -->
      <div class="order-actions-card card">
        <h2>订单操作</h2>
        <div class="actions">
          <!-- 取消订单按钮（仅待支付订单可见） -->
          <button
            v-if="order.status === 'pending'"
            @click="cancelOrder"
            class="btn btn-danger"
          >
            取消订单
          </button>
          <router-link to="/orders" class="btn btn-secondary">
            返回订单列表
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { orderAPI } from '@/api'

const route = useRoute()
const router = useRouter()

// 订单详情数据
const order = ref(null)

// 加载状态
const loading = ref(false)

// 错误信息
const error = ref('')

/**
 * 获取订单详情
 * 从后端 API 获取指定 ID 的订单详细信息
 */
const fetchOrder = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await orderAPI.getOrder(route.params.id)
    order.value = response
  } catch (err) {
    error.value = '加载订单详情失败，请稍后重试'
    console.error('加载订单详情失败:', err)
  } finally {
    loading.value = false
  }
}

/**
 * 取消订单
 * 将当前订单状态更新为已取消
 */
const cancelOrder = async () => {
  if (!confirm('确定要取消这个订单吗？')) return

  try {
    await orderAPI.cancelOrder(order.value.id)
    // 更新本地订单状态
    order.value.status = 'cancelled'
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

// 组件挂载时获取订单详情
onMounted(() => {
  fetchOrder()
})
</script>

<style scoped>
/* 页面标题样式 */
.order-detail h1 {
  margin-bottom: 30px;
  color: #333;
}

/* 详情内容容器布局 */
.detail-container {
  display: grid;
  gap: 20px;
}

/* 卡片标题样式 */
.order-info-card h2,
.order-items-card h2,
.order-actions-card h2 {
  margin-bottom: 20px;
  color: #333;
}

/* 信息行样式 */
.info-row {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #eee;
}

/* 移除最后一行的边框 */
.info-row:last-child {
  border-bottom: none;
}

/* 信息行标签样式 */
.info-row span:first-child {
  color: #666;
  font-weight: 500;
}

/* 信息行值样式 */
.info-row span:last-child {
  color: #333;
  font-weight: 500;
}

/* 订单状态标签样式 */
.order-status {
  padding: 4px 8px;
  border-radius: 4px;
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

/* 商品列表容器 */
.items-list {
  margin-bottom: 20px;
}

/* 商品行样式 */
.item-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #eee;
}

/* 移除最后一行的边框 */
.item-row:last-child {
  border-bottom: none;
}

/* 商品名称样式 */
.item-info h3 {
  font-size: 1rem;
  margin-bottom: 5px;
  color: #333;
}

/* 商品单价样式 */
.item-info p {
  color: #666;
  font-size: 0.9rem;
}

/* 商品详情区域 */
.item-details {
  display: flex;
  gap: 20px;
  align-items: center;
}

/* 商品数量样式 */
.quantity {
  color: #666;
}

/* 商品小计样式 */
.subtotal {
  font-weight: bold;
  color: #f44336;
  font-size: 1.1rem;
}

/* 总计行样式 */
.total-row {
  display: flex;
  justify-content: space-between;
  padding: 20px 0;
  border-top: 2px solid #eee;
  font-size: 1.3rem;
  font-weight: bold;
  color: #333;
}

/* 总金额样式 */
.total-amount {
  color: #f44336;
}

/* 操作按钮区域 */
.actions {
  display: flex;
  gap: 15px;
}

/* 操作按钮样式 */
.actions .btn {
  padding: 12px 24px;
}
</style>
