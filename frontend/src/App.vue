<template>
  <router-view />
</template>

<script setup>
// 根组件
</script>

<style>
/* 全局样式 - 专业蓝色主题 */
:root {
  --el-color-primary: #2563EB;
  --el-color-primary-light-3: #60A5FA;
  --el-color-primary-light-5: #93C5FD;
  --el-color-primary-light-7: #BFDBFE;
  --el-color-primary-light-8: #DBEAFE;
  --el-color-primary-light-9: #EFF6FF;
  --el-color-primary-dark-2: #1D4ED8;
  --primary-color: #2563EB;
  --bg-color: #F0F2F5;
  --sidebar-bg: #1E293B;
  --sidebar-text: #CBD5E1;
  --sidebar-active: #2563EB;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif; background: var(--bg-color); color: #1D2129; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-thumb { background: #C9CDD4; border-radius: 3px; }
</style>
