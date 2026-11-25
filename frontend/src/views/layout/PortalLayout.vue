<template>
  <div class="portal-layout">
    <!-- 顶部导航栏 -->
    <header class="portal-header">
      <div class="header-inner">
        <div class="header-left">
          <div class="brand" @click="goHome">
            <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%232563EB'%3E%3Cpath d='M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z'/%3E%3C/svg%3E" class="brand-icon" />
            <span class="brand-text">心理健康助手</span>
          </div>
          <nav class="nav-menu">
            <template v-for="menu in primaryMenus" :key="menu.id">
              <div class="nav-item" :class="{ active: isActive(menu.path) }" @click="handleNav(menu.path)">
                <el-icon :size="16"><component :is="menu.icon || 'Document'" /></el-icon>
                <span>{{ menu.name }}</span>
              </div>
            </template>
            <el-dropdown v-if="overflowMenus.length" trigger="click" @command="handleNav">
              <div class="nav-item more-entry" :class="{ active: hasOverflowActive }">
                <el-icon :size="16"><Grid /></el-icon>
                <span>更多</span>
                <el-icon :size="14"><ArrowDown /></el-icon>
              </div>
              <template #dropdown>
                <el-dropdown-menu class="portal-more-menu">
                  <el-dropdown-item
                    v-for="menu in overflowMenus"
                    :key="menu.id"
                    :command="menu.path"
                    :class="{ 'is-active': isActive(menu.path) }"
                  >
                    {{ menu.name }}
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </nav>
        </div>
        <div class="header-right">
          <el-badge :value="unreadCount" :hidden="!unreadCount" class="notify-badge">
            <el-icon class="header-action" :size="20" @click="goNotification"><Bell /></el-icon>
          </el-badge>
          <el-dropdown @command="handleCommand">
            <div class="user-block">
              <el-avatar :size="32" :src="userStore.userInfo.avatar || ''" class="user-avatar">
                {{ (userStore.userInfo.realName || userStore.userInfo.username || '').charAt(0) }}
              </el-avatar>
              <span class="user-name">{{ userStore.userInfo.realName || userStore.userInfo.username }}</span>
              <el-icon :size="14"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile"><el-icon><User /></el-icon>个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided><el-icon><SwitchButton /></el-icon>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </header>

    <!-- 内容区 -->
    <main class="portal-main">
      <div class="portal-content">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../../store/user'
import request from '../../utils/request'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const unreadCount = ref(0)

const menus = computed(() => userStore.menus)

// 将树形菜单打平为一维数组（只取叶子节点或无子级的菜单）
const flatMenus = computed(() => {
  const result = []
  for (const m of menus.value) {
    if (m.children && m.children.length) {
      for (const c of m.children) {
        result.push(c)
      }
    } else {
      result.push(m)
    }
  }
  return result
})

const visibleMenuCount = computed(() => userStore.userInfo.role === 'student' ? 5 : 4)

const primaryMenus = computed(() => flatMenus.value.slice(0, visibleMenuCount.value))

const overflowMenus = computed(() => flatMenus.value.slice(visibleMenuCount.value))

const hasOverflowActive = computed(() => overflowMenus.value.some(menu => isActive(menu.path)))

function isActive(path) {
  return route.path === path || route.path.startsWith(path + '/')
}

function goHome() {
  const role = userStore.userInfo.role
  if (role === 'counselor') router.push('/counselor/home')
  else router.push('/student/home')
}

onMounted(async () => {
  try {
    await userStore.fetchUserInfo()
    await userStore.fetchMenus()
    fetchUnread()
  } catch {
    userStore.logout()
    router.push('/login')
  }
})

function fetchUnread() {
  request.get('/notification/unread-count').then(res => {
    unreadCount.value = res.data?.count || 0
  }).catch(() => {})
}
setInterval(fetchUnread, 60000)

function handleNav(path) {
  if (path && path.startsWith('/')) router.push(path)
}

function goNotification() {
  const role = userStore.userInfo.role
  if (role === 'student') router.push('/student/notification')
  else router.push('/counselor/notification')
}

function handleCommand(cmd) {
  if (cmd === 'profile') {
    const role = userStore.userInfo.role
    if (role === 'counselor') router.push('/counselor-profile')
    else router.push('/profile')
  } else if (cmd === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.portal-layout {
  min-height: 100vh;
  background:
    radial-gradient(circle at top left, rgba(37, 99, 235, 0.08), transparent 28%),
    linear-gradient(180deg, #F8FBFF 0%, #F5F7FA 22%, #F7F8FC 100%);
}

/* ── 顶部导航 ── */
.portal-header {
  position: sticky; top: 0; z-index: 100;
  background: rgba(255, 255, 255, 0.86);
  border-bottom: 1px solid rgba(226, 232, 240, 0.9);
  backdrop-filter: blur(16px);
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.04);
}
.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  min-height: 72px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 12px 24px;
}
.header-left { display: flex; align-items: center; gap: 20px; min-width: 0; }
.brand { display: flex; align-items: center; gap: 8px; cursor: pointer; flex-shrink: 0; }
.brand-icon { width: 28px; height: 28px; }
.brand-text { font-size: 17px; font-weight: 700; color: #1D2129; white-space: nowrap; }

/* 导航菜单 */
.nav-menu {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
  padding: 6px;
  border: 1px solid rgba(226, 232, 240, 0.9);
  border-radius: 18px;
  background: rgba(248, 250, 252, 0.92);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.8);
}
.nav-item {
  display: flex; align-items: center; gap: 5px;
  padding: 9px 14px; border-radius: 12px;
  font-size: 14px; color: #475569; cursor: pointer;
  transition: all 0.2s ease; white-space: nowrap;
  flex-shrink: 0;
}
.nav-item:hover { background: #FFFFFF; color: #1D2129; }
.nav-item.active {
  background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
  color: #1D4ED8;
  font-weight: 600;
  box-shadow: 0 6px 16px rgba(37, 99, 235, 0.14);
}
.more-entry { user-select: none; }

.header-right { display: flex; align-items: center; gap: 18px; flex-shrink: 0; }
.header-action { cursor: pointer; color: #4E5969; transition: color 0.2s; }
.header-action:hover { color: #2563EB; }
.notify-badge { cursor: pointer; }

.user-block { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.user-avatar { background: #2563EB; color: #fff; font-size: 14px; }
.user-name { font-size: 14px; color: #1D2129; }

/* ── 内容区 ── */
.portal-main {
  padding: 24px 24px 40px;
}
.portal-content {
  max-width: 1200px;
  margin: 0 auto;
}

:deep(.portal-more-menu .el-dropdown-menu__item.is-active) {
  color: #1D4ED8;
  background: #EFF6FF;
  font-weight: 600;
}

@media (max-width: 1100px) {
  .header-inner {
    align-items: flex-start;
    flex-direction: column;
  }

  .header-left {
    width: 100%;
    flex-direction: column;
    align-items: flex-start;
  }

  .nav-menu {
    width: 100%;
    overflow-x: auto;
    scrollbar-width: none;
  }

  .nav-menu::-webkit-scrollbar {
    display: none;
  }

  .header-right {
    width: 100%;
    justify-content: flex-end;
  }
}

@media (max-width: 680px) {
  .header-inner,
  .portal-main {
    padding-left: 16px;
    padding-right: 16px;
  }

  .brand-text,
  .user-name {
    display: none;
  }
}
</style>
