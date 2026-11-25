<template>
  <div class="counselor-home">
    <!-- 欢迎横幅 -->
    <div class="welcome-banner">
      <div class="welcome-content">
        <h2>{{ greeting }}，{{ userStore.userInfo.realName || '咨询师' }} 👋</h2>
        <p class="welcome-desc">今天是 {{ today }}，{{ todaySummary }}</p>
        <div class="welcome-tags">
          <el-tag v-if="dashData.unreadCount > 0" type="warning" effect="plain" round>
            <el-icon><Bell /></el-icon> {{ dashData.unreadCount }} 条未读消息
          </el-tag>
          <el-tag v-if="dashData.pendingCount > 0" type="danger" effect="plain" round>
            <el-icon><Clock /></el-icon> {{ dashData.pendingCount }} 条待处理预约
          </el-tag>
        </div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stat-strip">
      <div class="stat-card" v-for="card in statCards" :key="card.label">
        <div class="stat-icon-wrapper" :style="{ background: card.bg }">
          <el-icon :size="22" :style="{ color: card.color }"><component :is="card.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-num">{{ card.value }}</div>
          <div class="stat-label">{{ card.label }}</div>
        </div>
      </div>
    </div>

    <!-- 快捷操作 -->
    <div class="quick-strip">
      <div class="quick-item" v-for="item in quickActions" :key="item.label" @click="$router.push(item.path)">
        <div class="quick-icon" :style="{ background: item.bg }">
          <el-icon :size="20" :color="item.color"><component :is="item.icon" /></el-icon>
        </div>
        <span>{{ item.label }}</span>
      </div>
    </div>

    <!-- 今日预约（全宽） -->
    <el-card class="section-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">📋 今日预约</span>
          <el-button type="primary" link @click="$router.push('/counselor/appointment')">全部预约</el-button>
        </div>
      </template>
      <div v-if="dashData.todayAppointments && dashData.todayAppointments.length" class="appt-list">
        <div v-for="a in dashData.todayAppointments" :key="a.id" class="appt-row">
          <div class="appt-student">
            <el-avatar :size="34" style="background: #E0E7FF; color: #6366F1; font-size: 13px; flex-shrink: 0;">
              {{ (a.studentName || '').slice(0, 1) }}
            </el-avatar>
            <div class="appt-student-info">
              <div class="appt-name">{{ a.studentName }}</div>
              <div class="appt-reason">{{ a.reason || '未填写原因' }}</div>
            </div>
          </div>
          <div class="appt-time-badge">{{ a.time }}</div>
          <el-tag :type="statusType(a.status)" size="small" effect="light">{{ statusMap[a.status] }}</el-tag>
          <div class="appt-actions">
            <el-button v-if="a.status === 'pending'" type="success" size="small" plain @click="confirmAppt(a)">
              <el-icon><Check /></el-icon> 确认
            </el-button>
            <el-button v-if="a.status === 'confirmed'" type="primary" size="small" plain @click="completeAppt(a)">
              <el-icon><Finished /></el-icon> 完成
            </el-button>
            <el-tag v-if="a.status === 'completed'" type="success" size="small" effect="plain">已完成</el-tag>
          </div>
        </div>
      </div>
      <el-empty v-else description="今日暂无预约" :image-size="60" />
    </el-card>

    <!-- 图表两列 -->
    <div class="chart-grid">
      <el-card class="section-card">
        <template #header><span class="card-title">📈 近7天咨询趋势</span></template>
        <div ref="trendChartRef" style="height: 250px;"></div>
      </el-card>
      <el-card class="section-card">
        <template #header><span class="card-title">📊 预约状态分布</span></template>
        <div ref="pieChartRef" style="height: 250px;"></div>
      </el-card>
    </div>

    <!-- 底部两栏 -->
    <div class="bottom-grid">
      <!-- 本周排班 -->
      <el-card class="section-card">
        <template #header>
          <div class="card-header">
            <span class="card-title">🗓️ 本周排班</span>
            <el-button type="primary" link @click="$router.push('/counselor/schedule')">管理</el-button>
          </div>
        </template>
        <div v-if="dashData.schedules && dashData.schedules.length" class="schedule-list">
          <div v-for="s in dashData.schedules" :key="s.id" class="schedule-item" :class="{ 'is-today': isTodayWeekday(s.weekdayNum) }">
            <div class="schedule-day">{{ s.weekday }}</div>
            <div class="schedule-time">{{ s.startTime }} - {{ s.endTime }}</div>
            <el-tag size="small" effect="plain" type="info">{{ s.maxCapacity }}人</el-tag>
          </div>
        </div>
        <el-empty v-else description="暂未设置排班" :image-size="50">
          <el-button type="primary" size="small" @click="$router.push('/counselor/schedule')">去设置</el-button>
        </el-empty>
      </el-card>

      <!-- 需关注学生 -->
      <el-card class="section-card">
        <template #header><span class="card-title">⚠️ 需关注学生</span></template>
        <div v-if="dashData.alertStudents && dashData.alertStudents.length" class="alert-list">
          <div v-for="a in dashData.alertStudents" :key="a.studentId" class="alert-item">
            <el-avatar :size="34" style="background: #FEE2E2; color: #EF4444; font-size: 13px; flex-shrink: 0;">
              {{ (a.studentName || '').slice(0, 1) }}
            </el-avatar>
            <div class="alert-info">
              <div class="alert-name">{{ a.studentName }}</div>
              <div class="alert-reason">{{ a.reason }}</div>
            </div>
            <el-tag :type="levelType(a.level)" size="small">{{ levelLabel(a.level) }}</el-tag>
          </div>
        </div>
        <el-empty v-else description="暂无预警学生" :image-size="50" />
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useUserStore } from '../../store/user'
import request from '../../utils/request'
import * as echarts from 'echarts'
import { formatTime } from '../../utils/date'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const trendChartRef = ref()
const pieChartRef = ref()
let trendChart = null
let pieChart = null

const dashData = ref({
  pendingCount: 0, todayCount: 0, monthCompleted: 0, totalStudents: 0,
  unreadCount: 0, todayAppointments: [], weekTrend: [], statusDist: [],
  schedules: [], alertStudents: [], totalCompleted: 0
})

const statusMap = { pending: '待确认', confirmed: '已确认', completed: '已完成', cancelled: '已取消', rejected: '已拒绝' }

const today = computed(() => formatTime(new Date(), 'YYYY-MM-DD'))
const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 12) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const todaySummary = computed(() => {
  const c = dashData.value.todayCount
  if (c === 0) return '今日无预约安排，可以整理学生档案'
  return `今日有 ${c} 个预约咨询`
})

const statCards = computed(() => [
  { label: '待处理预约', value: dashData.value.pendingCount, icon: 'Clock', color: '#F59E0B', bg: '#FEF3C7' },
  { label: '今日咨询', value: dashData.value.todayCount, icon: 'Calendar', color: '#3B82F6', bg: '#EFF6FF' },
  { label: '本月完成', value: dashData.value.monthCompleted, icon: 'Finished', color: '#22C55E', bg: '#F0FDF4' },
  { label: '累计服务学生', value: dashData.value.totalStudents, icon: 'User', color: '#8B5CF6', bg: '#F5F3FF' }
])

const quickActions = [
  { label: '预约管理', icon: 'List', color: '#3B82F6', bg: '#EFF6FF', path: '/counselor/appointment' },
  { label: '排班管理', icon: 'Calendar', color: '#22C55E', bg: '#F0FDF4', path: '/counselor/schedule' },
  { label: '学生档案', icon: 'User', color: '#F59E0B', bg: '#FEF3C7', path: '/counselor/student-profile' },
  { label: '消息通知', icon: 'Bell', color: '#EC4899', bg: '#FDF2F8', path: '/counselor/notification' },
]

function statusType(s) {
  return { pending: 'warning', confirmed: 'primary', completed: 'success', cancelled: 'info', rejected: 'danger' }[s] || 'info'
}

function levelType(l) {
  return { urgent: 'danger', important: 'warning', normal: 'info' }[l] || 'info'
}

function levelLabel(l) {
  return { urgent: '高', important: '中', normal: '低' }[l] || l
}

function isTodayWeekday(n) {
  const d = new Date().getDay()
  return n === (d === 0 ? 7 : d)
}

onMounted(async () => {
  try {
    const res = await request.get('/dashboard/counselor')
    if (res.data) dashData.value = { ...dashData.value, ...res.data }
  } catch {}
  await nextTick()
  initTrendChart()
  initPieChart()
})

function handleResize() {
  trendChart?.resize()
  pieChart?.resize()
}

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  pieChart?.dispose()
})

function initTrendChart() {
  if (!trendChartRef.value) return
  const data = dashData.value.weekTrend || []
  trendChart = echarts.init(trendChartRef.value)
  trendChart.setOption({
    tooltip: { trigger: 'axis', formatter: '{b}<br/>咨询数：<b>{c}</b>' },
    grid: { left: 40, right: 16, top: 16, bottom: 28 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLabel: { fontSize: 11 } },
    yAxis: { type: 'value', minInterval: 1, axisLabel: { fontSize: 11 } },
    series: [{
      type: 'bar', data: data.map(d => d.count), barWidth: 28, itemStyle: { borderRadius: [6, 6, 0, 0] },
      color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
        colorStops: [{ offset: 0, color: '#6366F1' }, { offset: 1, color: '#818CF8' }]
      }
    }]
  })
  window.addEventListener('resize', handleResize)
}

function initPieChart() {
  if (!pieChartRef.value) return
  const data = dashData.value.statusDist || []
  pieChart = echarts.init(pieChartRef.value)
  const colors = ['#F59E0B', '#3B82F6', '#22C55E', '#94A3B8', '#EF4444']
  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 0, itemWidth: 10, itemHeight: 10, textStyle: { fontSize: 11 } },
    color: colors,
    series: [{
      type: 'pie', radius: ['42%', '70%'], center: ['50%', '42%'],
      avoidLabelOverlap: false,
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 13, fontWeight: 'bold' } },
      data: data
    }]
  })
}

async function confirmAppt(row) {
  await request.put('/appointment/' + row.id + '/confirm')
  ElMessage.success('已确认')
  row.status = 'confirmed'
  dashData.value.pendingCount = Math.max(0, dashData.value.pendingCount - 1)
}

async function completeAppt(row) {
  await request.put('/appointment/' + row.id + '/complete')
  ElMessage.success('已完成')
  row.status = 'completed'
  dashData.value.monthCompleted += 1
}
</script>

<style scoped>
.counselor-home { display: flex; flex-direction: column; gap: 16px; padding-bottom: 24px; }

/* 欢迎横幅 */
.welcome-banner {
  padding: 28px 32px; border-radius: 16px;
  background: linear-gradient(135deg, #059669 0%, #0891B2 50%, #6366F1 100%);
  color: #fff; position: relative; overflow: hidden;
}
.welcome-banner::before {
  content: ''; position: absolute; top: -60%; right: -10%; width: 300px; height: 300px;
  background: rgba(255,255,255,0.08); border-radius: 50%;
}
.welcome-banner::after {
  content: ''; position: absolute; bottom: -40%; left: 20%; width: 200px; height: 200px;
  background: rgba(255,255,255,0.05); border-radius: 50%;
}
.welcome-content { position: relative; z-index: 1; }
.welcome-content h2 { font-size: 22px; margin: 0 0 6px; font-weight: 700; }
.welcome-desc { font-size: 14px; opacity: 0.9; margin: 0 0 12px; }
.welcome-tags { display: flex; gap: 8px; flex-wrap: wrap; }
.welcome-tags .el-tag { background: rgba(255,255,255,0.18); border-color: rgba(255,255,255,0.3); color: #fff; }

/* 统计卡片条 */
.stat-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.stat-card {
  display: flex; align-items: center; gap: 12px;
  padding: 16px; border-radius: 12px;
  background: #fff; border: 1px solid #F0F0F0;
  transition: all 0.25s ease;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,0,0,0.06); }
.stat-icon-wrapper {
  width: 44px; height: 44px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.stat-num { font-size: 24px; font-weight: 700; color: #1D2129; line-height: 1.2; }
.stat-label { font-size: 12px; color: #86909C; margin-top: 2px; }

/* 快捷操作条 */
.quick-strip {
  display: flex; gap: 10px; padding: 14px 20px;
  background: #fff; border-radius: 12px; border: 1px solid #F0F0F0;
}
.quick-item {
  flex: 1; display: flex; align-items: center; justify-content: center; gap: 8px;
  padding: 10px 4px; border-radius: 10px; cursor: pointer;
  transition: all 0.2s ease;
}
.quick-item:hover { background: #F7F8FA; transform: translateY(-1px); }
.quick-icon {
  width: 36px; height: 36px; border-radius: 9px;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.quick-item span { font-size: 13px; color: #4E5969; white-space: nowrap; }

/* 通用卡片 */
.section-card { border-radius: 12px; }
.section-card :deep(.el-card__header) { padding: 14px 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.card-title { font-weight: 600; font-size: 15px; color: #1D2129; }

/* 今日预约列表 */
.appt-list { display: flex; flex-direction: column; gap: 0; }
.appt-row {
  display: flex; align-items: center; gap: 16px;
  padding: 14px 16px; border-bottom: 1px solid #F2F3F5;
  transition: background 0.2s;
}
.appt-row:last-child { border-bottom: none; }
.appt-row:hover { background: #FAFBFC; }
.appt-student { display: flex; align-items: center; gap: 10px; min-width: 160px; }
.appt-student-info { min-width: 0; }
.appt-name { font-size: 14px; font-weight: 500; color: #1D2129; }
.appt-reason { font-size: 12px; color: #86909C; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 200px; }
.appt-time-badge {
  padding: 4px 12px; border-radius: 8px;
  background: #EFF6FF; color: #3B82F6; font-size: 13px; font-weight: 600;
  white-space: nowrap;
}
.appt-actions { margin-left: auto; flex-shrink: 0; }

/* 图表两列 */
.chart-grid { display: grid; grid-template-columns: 1.4fr 1fr; gap: 16px; }

/* 底部两栏 */
.bottom-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }

/* 排班列表 */
.schedule-list { display: flex; flex-direction: column; gap: 8px; }
.schedule-item {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 12px; border-radius: 8px; background: #FAFBFC;
  transition: all 0.2s ease;
}
.schedule-item.is-today { background: #EFF6FF; border-left: 3px solid #3B82F6; }
.schedule-day { font-weight: 600; font-size: 14px; color: #1D2129; min-width: 40px; }
.schedule-time { flex: 1; font-size: 13px; color: #4E5969; }

/* 预警学生列表 */
.alert-list { display: flex; flex-direction: column; gap: 10px; }
.alert-item { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid #F2F3F5; }
.alert-item:last-child { border-bottom: none; }
.alert-info { flex: 1; min-width: 0; }
.alert-name { font-size: 14px; font-weight: 500; color: #1D2129; }
.alert-reason { font-size: 12px; color: #86909C; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
</style>
