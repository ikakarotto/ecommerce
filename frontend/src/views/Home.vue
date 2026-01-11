<template>
  <div class="home">
    <!-- 主横幅区域 -->
    <div class="hero">
      <h1>欢迎来到电商内部运营系统</h1>
      <p>发现优质商品，享受便捷购物体验</p>
      <router-link to="/products" class="btn btn-primary">开始购物</router-link>
    </div>
    <!-- 特性展示区域 -->
    <div class="features">
      <div class="feature">
        <h3>🛍️ 丰富商品</h3>
        <p>精选各类优质商品，满足您的购物需求</p>
      </div>
      <div class="feature">
        <h3>🚀 快速配送</h3>
        <p>高效物流配送，让您尽快收到心仪商品</p>
      </div>
      <div class="feature">
        <h3>🔒 安全支付</h3>
        <p>安全可靠的支付系统，保障您的资金安全</p>
      </div>
    </div>
  </div>
</template>

<script setup>
// 首页组件，展示欢迎信息和系统特性
</script>

<style scoped>
/* 首页容器样式 */
.home {
  padding: 40px 0;
}

/* 主横幅样式 */
.hero {
  text-align: center;
  padding: 60px 20px;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  border-radius: 8px;
  margin-bottom: 40px;
}

.hero h1 {
  font-size: 3rem;
  margin-bottom: 20px;
}

.hero p {
  font-size: 1.2rem;
  margin-bottom: 30px;
  opacity: 0.9;
}

.hero .btn {
  background: white;
  color: #4CAF50;
  padding: 15px 40px;
  font-size: 1.1rem;
}

.hero .btn:hover {
  background: #f5f5f5;
}

/* 特性网格样式 */
.features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 30px;
  margin-top: 40px;
}

.feature {
  background: white;
  padding: 30px;
  border-radius: 8px;
  text-align: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.feature h3 {
  font-size: 1.5rem;
  margin-bottom: 15px;
  color: #333;
}

.feature p {
  color: #666;
  line-height: 1.6;
}
</style>
