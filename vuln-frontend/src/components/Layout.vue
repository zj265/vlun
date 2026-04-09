<template>
  <div class="layout-container">
    <!-- 侧边栏 -->
    <el-aside width="200px" class="layout-aside">
      <div class="logo-container">
        <h2>漏洞跟踪平台</h2>
      </div>
      <!-- 菜单配置：默认激活仪表盘、开启路由跳转、绑定样式类 -->
      <el-menu
        default-active="/dashboard"
        class="layout-menu"
        router
        unique-opened  
      >
        <el-menu-item index="/dashboard">
          <el-icon><Dashboard /></el-icon>
          <span>控制台</span>
        </el-menu-item>
        
        <el-sub-menu index="1">
          <template #title>
            <el-icon><Warning /></el-icon>
            <span>漏洞管理</span>
          </template>
          <el-menu-item index="/vulnerability">漏洞列表</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="2">
          <template #title>
            <el-icon><Server /></el-icon>
            <span>资产管理</span>
          </template>
          <el-menu-item index="/asset">资产列表</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="3">
          <template #title>
            <el-icon><Bell /></el-icon>
            <span>订阅管理</span>
          </template>
          <el-menu-item index="/subscription">订阅列表</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="4">
          <template #title>
            <el-icon><Ticket /></el-icon>
            <span>工单管理</span>
          </template>
          <el-menu-item index="/workorder">工单列表</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="5">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>报表中心</span>
          </template>
          <el-menu-item index="/report">报表导出</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>

    <!-- 主内容区 -->
    <el-container class="layout-main">
      <!-- 顶部导航 -->
      <el-header class="layout-header">
        <div class="header-right">
          <el-dropdown>
            <span class="user-info">
              <el-icon><User /></el-icon>
              {{ $store.getters['user/username'] || '匿名用户' }}
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 内容区域 -->
      <el-main class="layout-content">
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
// 1. 导入需要使用的 Element Plus 图标（解决组件解析失败报错）
import { Dashboard, Warning, Server, Bell, Ticket, Document, User } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'

const store = useStore()
const router = useRouter()

// 退出登录（兜底处理：防止dispatch失败、路由跳转失败报错）
const handleLogout = async () => {
  try {
    // 兜底：判断store中是否存在user/logout action，避免直接调用报错
    if (store._actions['user/logout']) {
      await store.dispatch('user/logout')
    } else {
      // 模拟退出登录：清除本地存储
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
    }
    // 路由跳转：捕获可能的报错
    await router.push('/login')
    ElMessage.success('退出登录成功')
  } catch (error) {
    console.error('退出登录失败：', error)
    ElMessage.error('退出登录失败，请重试')
  }
}
</script>

<style scoped>
.layout-container {
  height: 100%;
  display: flex;
}

.layout-aside {
  background-color: #2e3b4e;
  color: #fff;
  height: 100vh;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
}

.logo-container {
  text-align: center;
  padding: 20px 0;
  border-bottom: 1px solid #404958;
}

.logo-container h2 {
  color: #fff;
  margin: 0;
  font-size: 16px;
}

.layout-menu {
  border-right: none;
  background-color: #2e3b4e;
  color: #fff;
  padding-top: 20px;  /* 增加内边距，优化布局 */
}

.layout-menu :deep(.el-menu-item) {
  color: #b3bcc5;
  height: 48px;
  line-height: 48px;
}

.layout-menu :deep(.el-menu-item:hover),
.layout-menu :deep(.el-menu-item.is-active) {
  background-color: #1f2d3d;
  color: #fff;
}

.layout-menu :deep(.el-sub-menu__title) {
  color: #b3bcc5;
  height: 48px;
  line-height: 48px;
}

.layout-menu :deep(.el-sub-menu__title:hover) {
  color: #fff;
}

.layout-main {
  margin-left: 200px;
  width: calc(100% - 200px);
  height: 100vh;
  overflow: auto;
}

.layout-header {
  background-color: #fff;
  color: #333;
  line-height: 60px;
  padding: 0 20px;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  justify-content: flex-end;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  cursor: pointer;
  margin-right: 20px;
  display: flex;
  align-items: center;
  gap: 8px;  /* 增加图标与文字间距，优化视觉 */
}

.layout-content {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 60px);
}
</style>