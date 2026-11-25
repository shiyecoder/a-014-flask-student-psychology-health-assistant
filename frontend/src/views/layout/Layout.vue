<template>
  <!-- 主布局 -->
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo-area">
        <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%232563EB'%3E%3Cpath d='M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z'/%3E%3C/svg%3E" class="logo-icon" />
        <span v-show="!isCollapse" class="logo-text">心理健康助手</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :router="false"
        background-color="#1E293B"
        text-color="#CBD5E1"
        active-text-color="#60A5FA"
        @select="handleMenuSelect"
      >
        <template v-for="menu in menus" :key="menu.id">
          <!-- 有子菜单 -->
          <el-sub-menu v-if="menu.children && menu.children.length" :index="String(menu.id)">
            <template #title>
              <el-icon><component :is="menu.icon || 'Folder'" /></el-icon>
              <span>{{ menu.name }}</span>
            </template>
            <el-menu-item v-for="child in menu.children" :key="child.id" :index="child.path">
              <el-icon><component :is="child.icon || 'Document'" /></el-icon>
              <span>{{ child.name }}</span>
            </el-menu-item>
          </el-sub-menu>
          <!-- 无子菜单 -->
          <el-menu-item v-else :index="menu.path">
            <el-icon><component :is="menu.icon || 'Document'" /></el-icon>
            <span>{{ menu.name }}</span>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <el-container>
      <!-- 顶部栏 -->
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon class="collapse-btn" @click="isCollapse = !isCollapse">
            <component :is="isCollapse ? 'Expand' : 'Fold'" />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <!-- 未读通知 -->
          <el-badge :value="unreadCount" :hidden="!unreadCount" class="notify-badge">
            <el-icon class="header-icon" @click="goNotification"><Bell /></el-icon>
          </el-badge>
          <!-- 用户信息 -->
          <el-dropdown @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="32" :src="userStore.userInfo.avatar || ''" class="user-avatar">
                {{ (userStore.userInfo.realName || userStore.userInfo.username || '').charAt(0) }}
              </el-avatar>
              <span class="user-name">{{ userStore.userInfo.realName || userStore.userInfo.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile"><el-icon><User /></el-icon>个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided><el-icon><SwitchButton /></el-icon>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 内容区 -->
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../../store/user'
import request from '../../utils/request'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const isCollapse = ref(false)
const unreadCount = ref(0)

// 当前页面标题
const currentTitle = computed(() => route.meta.title || '')

// 当前激活的菜单
const activeMenu = computed(() => route.path)

// 菜单数据
const menus = computed(() => userStore.menus)

onMounted(async () => {
  // 加载用户信息和菜单
  try {
    await userStore.fetchUserInfo()
    await userStore.fetchMenus()
    fetchUnread()
  } catch {
    userStore.logout()
    router.push('/login')
  }
})

// 定时刷新未读消息数
function fetchUnread() {
  request.get('/notification/unread-count').then(res => {
    unreadCount.value = res.data?.count || 0
  }).catch(() => {})
}
setInterval(fetchUnread, 60000)

function handleMenuSelect(path) {
  if (path && path.startsWith('/')) {
    router.push(path)
  }
}

function goNotification() {
  const role = userStore.userInfo.role
  if (role === 'student') router.push('/student/notification')
  else if (role === 'counselor') router.push('/counselor/notification')
  else router.push('/admin/notification')
}

function handleCommand(cmd) {
  if (cmd === 'profile') router.push('/profile')
  else if (cmd === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout-container { height: 100vh; }
.layout-aside { background: #1E293B; transition: width 0.3s; overflow: hidden; }
.logo-area { height: 56px; display: flex; align-items: center; justify-content: center; gap: 8px; border-bottom: 1px solid #334155; }
.logo-icon { width: 28px; height: 28px; }
.logo-text { color: #F1F5F9; font-size: 16px; font-weight: 600; white-space: nowrap; }
.layout-aside :deep(.el-menu) { border: none; }
.layout-header { background: #fff; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 1px 4px rgba(0,0,0,0.08); z-index: 10; padding: 0 20px; height: 56px; }
.header-left { display: flex; align-items: center; gap: 16px; }
.collapse-btn { font-size: 20px; cursor: pointer; color: #4E5969; }
.header-right { display: flex; align-items: center; gap: 20px; }
.header-icon { font-size: 20px; cursor: pointer; color: #4E5969; }
.notify-badge { cursor: pointer; }
.user-info { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.user-avatar { background: #2563EB; color: #fff; font-size: 14px; }
.user-name { font-size: 14px; color: #1D2129; }
.layout-main { background: #F0F2F5; padding: 16px; overflow-y: auto; }
</style>
