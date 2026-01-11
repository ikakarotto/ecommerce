<!--
  管理后台组件
  @description 提供商品管理和订单管理的后台界面，仅管理员可访问
  @author DevOps Team
  @created 2025-01-10
-->
<template>
  <div class="admin">
    <!-- 页面标题 -->
    <h1>管理后台</h1>

    <!-- 标签页切换：商品管理 / 订单管理 / 用户管理 -->
    <div class="admin-tabs">
      <button
        :class="{ active: activeTab === 'products' }"
        @click="activeTab = 'products'"
      >
        商品管理
      </button>
      <button
        :class="{ active: activeTab === 'orders' }"
        @click="activeTab = 'orders'"
      >
        订单管理
      </button>
      <button
        :class="{ active: activeTab === 'users' }"
        @click="activeTab = 'users'"
      >
        用户管理
      </button>
    </div>

    <!-- 商品管理标签页内容 -->
    <div v-if="activeTab === 'products'" class="products-section">
      <!-- 区域标题和添加商品按钮 -->
      <div class="section-header">
        <h2>商品管理</h2>
        <button @click="showProductModal = true" class="btn btn-primary">添加商品</button>
      </div>

      <!-- 加载状态提示 -->
      <div v-if="loadingProducts" class="loading">加载中...</div>

      <!-- 空状态提示 -->
      <div v-else-if="products.length === 0" class="empty">暂无商品</div>

      <!-- 商品列表表格 -->
      <div v-else class="products-table">
        <table>
          <!-- 表头 -->
          <thead>
            <tr>
              <th>ID</th>
              <th>商品名称</th>
              <th>价格</th>
              <th>库存</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <!-- 表格内容 -->
          <tbody>
            <tr v-for="product in products" :key="product.id">
              <td>{{ product.id }}</td>
              <td>{{ product.name }}</td>
              <td>¥{{ product.price.toFixed(2) }}</td>
              <td>{{ product.stock }}</td>
              <td>
                <!-- 商品状态标签：上架/下架 -->
                <span :class="product.is_active ? 'status-active' : 'status-inactive'">
                  {{ product.is_active ? '上架' : '下架' }}
                </span>
              </td>
              <td>
                <!-- 操作按钮：编辑/删除 -->
                <button @click="editProduct(product)" class="btn btn-secondary">编辑</button>
                <button @click="deleteProduct(product.id)" class="btn btn-danger">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 订单管理标签页内容 -->
    <div v-if="activeTab === 'orders'" class="orders-section">
      <!-- 区域标题 -->
      <div class="section-header">
        <h2>订单管理</h2>
      </div>

      <!-- 加载状态提示 -->
      <div v-if="loadingOrders" class="loading">加载中...</div>

      <!-- 空状态提示 -->
      <div v-else-if="orders.length === 0" class="empty">暂无订单</div>

      <!-- 订单列表表格 -->
      <div v-else class="orders-table">
        <table>
          <!-- 表头 -->
          <thead>
            <tr>
              <th>订单号</th>
              <th>用户</th>
              <th>总金额</th>
              <th>状态</th>
              <th>下单时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <!-- 表格内容 -->
          <tbody>
            <tr v-for="order in orders" :key="order.id">
              <td>#{{ order.id }}</td>
              <td>{{ order.user?.username || '-' }}</td>
              <td>¥{{ order.total_amount.toFixed(2) }}</td>
              <td>
                <!-- 订单状态标签 -->
                <span :class="getStatusClass(order.status)">
                  {{ getStatusText(order.status) }}
                </span>
              </td>
              <td>{{ formatDate(order.created_at) }}</td>
              <td>
                <!-- 订单状态下拉选择器（已取消订单除外） -->
                <select
                  v-if="order.status !== 'cancelled'"
                  v-model="order.status"
                  @change="updateOrderStatus(order)"
                  class="status-select"
                >
                  <option value="pending">待支付</option>
                  <option value="paid">已支付</option>
                  <option value="shipped">已发货</option>
                  <option value="delivered">已送达</option>
                </select>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 用户管理标签页内容 -->
    <div v-if="activeTab === 'users'" class="users-section">
      <!-- 区域标题 -->
      <div class="section-header">
        <h2>用户管理</h2>
      </div>

      <!-- 加载状态提示 -->
      <div v-if="loadingUsers" class="loading">加载中...</div>

      <!-- 空状态提示 -->
      <div v-else-if="users.length === 0" class="empty">暂无用户</div>

      <!-- 用户列表表格 -->
      <div v-else class="users-table">
        <table>
          <!-- 表头 -->
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>最后登录</th>
              <th>最后登出</th>
              <th>注册时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <!-- 表格内容 -->
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>{{ user.id }}</td>
              <td>{{ user.username }}</td>
              <td>{{ user.email }}</td>
              <td>
                <span :class="user.role === 'admin' ? 'role-admin' : 'role-user'">
                  {{ user.role === 'admin' ? '管理员' : '普通用户' }}
                </span>
              </td>
              <td>
                <span :class="user.is_active ? 'status-active' : 'status-inactive'">
                  {{ user.is_active ? '正常' : '已禁用' }}
                </span>
              </td>
              <td>{{ formatDate(user.last_login_at) }}</td>
              <td>{{ formatDate(user.last_logout_at) }}</td>
              <td>{{ formatDate(user.created_at) }}</td>
              <td>
                <button @click="editUser(user)" class="btn btn-secondary">编辑</button>
                <button @click="deleteUser(user.id)" class="btn btn-danger">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 商品添加/编辑模态框组件 -->
    <ProductModal
      v-if="showProductModal"
      :product="editingProduct"
      @close="showProductModal = false"
      @save="handleProductSave"
    />

    <!-- 用户编辑模态框组件 -->
    <UserModal
      v-if="showUserModal"
      :user="editingUser"
      @close="showUserModal = false"
      @save="handleUserSave"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { productAPI, orderAPI, authAPI } from '@/api'
import ProductModal from '@/components/ProductModal.vue'
import UserModal from '@/components/UserModal.vue'

// 响应式数据：当前激活的标签页（products、orders 或 users）
const activeTab = ref('products')

// 响应式数据：商品列表
const products = ref([])

// 响应式数据：订单列表
const orders = ref([])

// 响应式数据：用户列表
const users = ref([])

// 响应式数据：商品列表加载状态
const loadingProducts = ref(false)

// 响应式数据：订单列表加载状态
const loadingOrders = ref(false)

// 响应式数据：用户列表加载状态
const loadingUsers = ref(false)

// 响应式数据：是否显示商品模态框
const showProductModal = ref(false)

// 响应式数据：是否显示用户模态框
const showUserModal = ref(false)

// 响应式数据：当前正在编辑的商品（null 表示新增模式）
const editingProduct = ref(null)

// 响应式数据：当前正在编辑的用户
const editingUser = ref(null)

/**
 * 获取商品列表
 * 从后端 API 获取所有商品（包括已下架的商品）
 */
const fetchProducts = async () => {
  loadingProducts.value = true
  try {
    const response = await productAPI.getProducts({ active_only: false })
    products.value = response
  } catch (err) {
    console.error('加载商品失败:', err)
    alert('加载商品失败')
  } finally {
    loadingProducts.value = false
  }
}

/**
 * 获取订单列表
 * 从后端 API 获取所有订单
 */
const fetchOrders = async () => {
  loadingOrders.value = true
  try {
    const response = await orderAPI.getAllOrders()
    orders.value = response.data || response
  } catch (err) {
    console.error('加载订单失败:', err)
    alert('加载订单失败')
  } finally {
    loadingOrders.value = false
  }
}

/**
 * 获取用户列表
 * 从后端 API 获取所有用户
 */
const fetchUsers = async () => {
  loadingUsers.value = true
  try {
    const response = await authAPI.getUsers()
    users.value = response
  } catch (err) {
    console.error('加载用户失败:', err)
    alert('加载用户失败')
  } finally {
    loadingUsers.value = false
  }
}

/**
 * 编辑商品
 * 打开商品编辑模态框，并填充商品数据
 * @param {object} product - 要编辑的商品对象
 */
const editProduct = (product) => {
  editingProduct.value = { ...product }
  showProductModal.value = true
}

/**
 * 删除商品
 * 从后端 API 删除指定商品，并从本地列表中移除
 * @param {number} productId - 要删除的商品 ID
 */
const deleteProduct = async (productId) => {
  if (!confirm('确定要删除这个商品吗？')) return

  try {
    await productAPI.deleteProduct(productId)
    products.value = products.value.filter(p => p.id !== productId)
    alert('商品已删除')
  } catch (err) {
    alert('删除商品失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 处理商品保存
 * 根据是否为编辑模式，调用创建或更新商品 API
 * @param {object} productData - 商品数据
 */
const handleProductSave = async (productData) => {
  try {
    if (editingProduct.value) {
      // 编辑模式：更新现有商品
      await productAPI.updateProduct(editingProduct.value.id, productData)
      const index = products.value.findIndex(p => p.id === editingProduct.value.id)
      if (index !== -1) {
        products.value[index] = { ...products.value[index], ...productData }
      }
    } else {
      // 新增模式：创建新商品
      const response = await productAPI.createProduct(productData)
      products.value.unshift(response)
    }
    // 关闭模态框并重置编辑状态
    showProductModal.value = false
    editingProduct.value = null
    alert('保存成功')
  } catch (err) {
    alert('保存失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 编辑用户
 * 打开用户编辑模态框，并填充用户数据
 * @param {object} user - 要编辑的用户对象
 */
const editUser = (user) => {
  editingUser.value = { ...user }
  showUserModal.value = true
}

/**
 * 删除用户
 * 从后端 API 删除指定用户，并从本地列表中移除
 * @param {number} userId - 要删除的用户 ID
 */
const deleteUser = async (userId) => {
  if (!confirm('确定要删除这个用户吗？')) return

  try {
    await authAPI.deleteUser(userId)
    users.value = users.value.filter(u => u.id !== userId)
    alert('用户已删除')
  } catch (err) {
    alert('删除用户失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 处理用户保存
 * 调用后端 API 更新用户信息
 * @param {object} userData - 用户数据
 */
const handleUserSave = async (userData) => {
  try {
    await authAPI.updateUser(editingUser.value.id, userData)
    const index = users.value.findIndex(u => u.id === editingUser.value.id)
    if (index !== -1) {
      users.value[index] = { ...users.value[index], ...userData }
    }
    // 关闭模态框并重置编辑状态
    showUserModal.value = false
    editingUser.value = null
    alert('保存成功')
  } catch (err) {
    alert('保存失败: ' + (err.message || '未知错误'))
  }
}

/**
 * 更新订单状态
 * 调用后端 API 更新订单状态
 * @param {object} order - 订单对象
 */
const updateOrderStatus = async (order) => {
  try {
    await orderAPI.updateOrderStatus(order.id, { status: order.status })
    alert('订单状态已更新')
  } catch (err) {
    alert('更新订单状态失败: ' + (err.message || '未知错误'))
    // 更新失败时重新获取订单列表以恢复原始状态
    fetchOrders()
  }
}

/**
 * 格式化日期时间
 * @param {string} dateString - ISO 格式的日期字符串
 * @returns {string} 格式化后的日期时间字符串
 */
const formatDate = (dateString) => {
  if (!dateString) return '-'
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

// 组件挂载时获取商品列表、订单列表和用户列表
onMounted(() => {
  fetchProducts()
  fetchOrders()
  fetchUsers()
})
</script>

<style scoped>
/* 页面标题样式 */
.admin h1 {
  margin-bottom: 30px;
  color: #333;
}

/* 标签页容器样式 */
.admin-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
}

/* 标签页按钮基础样式 */
.admin-tabs button {
  padding: 12px 24px;
  border: 2px solid #ddd;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  font-weight: 500;
  color: #666;
  transition: all 0.3s;
}

/* 标签页按钮悬停样式 */
.admin-tabs button:hover {
  border-color: #4CAF50;
  color: #4CAF50;
}

/* 激活状态的标签页按钮样式 */
.admin-tabs button.active {
  background: #4CAF50;
  border-color: #4CAF50;
  color: white;
}

/* 区域头部容器样式 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

/* 区域标题样式 */
.section-header h2 {
  color: #333;
}

/* 商品和订单表格容器样式 */
.products-table,
.orders-table,
.users-table {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow-x: auto;
}

/* 表格基础样式 */
table {
  width: 100%;
  border-collapse: collapse;
}

/* 表格单元格样式 */
th,
td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

/* 表头样式 */
th {
  background: #f5f5f5;
  font-weight: 600;
  color: #333;
}

/* 表格内容样式 */
td {
  color: #666;
}

/* 商品上架状态样式 */
.status-active {
  color: #4CAF50;
  font-weight: 500;
}

/* 商品下架状态样式 */
.status-inactive {
  color: #f44336;
  font-weight: 500;
}

/* 用户管理员角色样式 */
.role-admin {
  background: #e8f5e9;
  color: #2e7d32;
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: 500;
}

/* 用户普通角色样式 */
.role-user {
  background: #f5f5f5;
  color: #666;
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: 500;
}

/* 订单待支付状态样式 */
.status-pending {
  background: #fff3e0;
  color: #e65100;
  padding: 4px 8px;
  border-radius: 4px;
}

/* 订单已支付状态样式 */
.status-paid {
  background: #e3f2fd;
  color: #1565c0;
  padding: 4px 8px;
  border-radius: 4px;
}

/* 订单已发货状态样式 */
.status-shipped {
  background: #e8f5e9;
  color: #2e7d32;
  padding: 4px 8px;
  border-radius: 4px;
}

/* 订单已送达状态样式 */
.status-delivered {
  background: #f3e5f5;
  color: #7b1fa2;
  padding: 4px 8px;
  border-radius: 4px;
}

/* 订单已取消状态样式 */
.status-cancelled {
  background: #ffebee;
  color: #c62828;
  padding: 4px 8px;
  border-radius: 4px;
}

/* 订单状态下拉选择器样式 */
.status-select {
  padding: 6px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
}

/* 空状态提示样式 */
.empty {
  text-align: center;
  padding: 60px 20px;
  color: #999;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
</style>
