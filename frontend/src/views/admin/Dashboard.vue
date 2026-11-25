<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="16">
      <el-col :span="6" v-for="card in statCards" :key="card.label">
        <el-card shadow="hover" class="stat-card" :style="{ borderTop: '3px solid ' + card.color }">
          <div class="stat-content">
            <div>
              <div class="stat-num">{{ card.value }}</div>
              <div class="stat-label">{{ card.label }}</div>
            </div>
            <el-icon :style="{ color: card.color, fontSize: '36px' }"><component :is="card.icon" /></el-icon>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <!-- 图表区域 -->
    <el-row :gutter="16" style="margin-top: 16px;">
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">用户注册趋势</span></template>
          <div ref="registerTrendRef" style="height: 280px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">情绪分布统计</span></template>
          <div ref="emotionDistRef" style="height: 280px;"></div>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-top: 16px;">
      <el-col :span="8">
        <el-card>
          <template #header><span class="card-title">日记发布趋势</span></template>
          <div ref="diaryTrendRef" style="height: 250px;"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header><span class="card-title">预约状态分布</span></template>
          <div ref="appointmentPieRef" style="height: 250px;"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header><span class="card-title">预警等级分布</span></template>
          <div ref="alertPieRef" style="height: 250px;"></div>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-top: 16px;">
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">月度测评完成数</span></template>
          <div ref="assessmentBarRef" style="height: 260px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">各学院学生统计</span></template>
          <div ref="collegeBarRef" style="height: 260px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import request from '../../utils/request'
import * as echarts from 'echarts'

// 统计卡片
const statCards = ref([
  { label: '学生总数', value: 0, icon: 'User', color: '#2563EB' },
  { label: '咨询师数', value: 0, icon: 'Avatar', color: '#22C55E' },
  { label: '今日日记', value: 0, icon: 'EditPen', color: '#F59E0B' },
  { label: '待处理预警', value: 0, icon: 'Warning', color: '#EF4444' }
])

// 图表引用
const registerTrendRef = ref()
const emotionDistRef = ref()
const diaryTrendRef = ref()
const appointmentPieRef = ref()
const alertPieRef = ref()
const assessmentBarRef = ref()
const collegeBarRef = ref()

onMounted(async () => {
  await nextTick()
  try {
    const res = await request.get('/admin/dashboard')
    const d = res.data || {}

    // 填充统计卡片
    statCards.value[0].value = d.studentCount || 0
    statCards.value[1].value = d.counselorCount || 0
    statCards.value[2].value = d.todayDiaryCount || 0
    statCards.value[3].value = d.pendingAlertCount || 0

    // 初始化所有图表
    initRegisterTrend(d.registerTrend || [])
    initEmotionDist(d.emotionDist || [])
    initDiaryTrend(d.diaryTrend || [])
    initAppointmentPie(d.appointmentStats || [])
    initAlertPie(d.alertStats || [])
    initAssessmentBar(d.assessmentMonthly || [])
    initCollegeBar(d.collegeStats || [])
  } catch {}
  // 监听窗口大小变化，刷新图表
  window.addEventListener('resize', handleResize)
})

// 保存图表实例用于resize
const charts = []
function handleResize() { charts.forEach(c => c.resize()) }

function initRegisterTrend(data) {
  if (!registerTrendRef.value) return
  const chart = echarts.init(registerTrendRef.value)
  charts.push(chart)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 50, right: 20, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: data.map(d => d.date) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{ type: 'line', data: data.map(d => d.count || d.value), smooth: true, lineStyle: { color: '#2563EB', width: 2 }, areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(37,99,235,0.3)' }, { offset: 1, color: 'rgba(37,99,235,0)' }] } }, itemStyle: { color: '#2563EB' } }]
  })
}

function initEmotionDist(data) {
  if (!emotionDistRef.value) return
  const chart = echarts.init(emotionDistRef.value)
  charts.push(chart)
  const colors = { '积极': '#22C55E', '中性': '#F59E0B', '消极': '#EF4444' }
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['40%', '70%'], label: { formatter: '{b}: {d}%' },
      data: data.map(d => ({ value: d.count || d.value, name: d.name || d.label, itemStyle: { color: colors[d.name || d.label] } }))
    }]
  })
}

function initDiaryTrend(data) {
  if (!diaryTrendRef.value) return
  const chart = echarts.init(diaryTrendRef.value)
  charts.push(chart)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 10, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLabel: { fontSize: 10 } },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{ type: 'bar', data: data.map(d => d.count || d.value), itemStyle: { color: '#2563EB', borderRadius: [4, 4, 0, 0] } }]
  })
}

function initAppointmentPie(data) {
  if (!appointmentPieRef.value) return
  const chart = echarts.init(appointmentPieRef.value)
  charts.push(chart)
  const colorMap = { '待确认': '#F59E0B', '已确认': '#2563EB', '已完成': '#22C55E', '已取消': '#9CA3AF', '已拒绝': '#EF4444' }
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, textStyle: { fontSize: 11 } },
    series: [{
      type: 'pie', radius: '65%', label: { show: false },
      data: data.map(d => ({ value: d.count || d.value, name: d.name || d.label, itemStyle: { color: colorMap[d.name || d.label] } }))
    }]
  })
}

function initAlertPie(data) {
  if (!alertPieRef.value) return
  const chart = echarts.init(alertPieRef.value)
  charts.push(chart)
  const colorMap = { '低': '#F59E0B', '中': '#F97316', '高': '#EF4444' }
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['35%', '60%'], roseType: 'radius',
      data: data.map(d => ({ value: d.count || d.value, name: d.name || d.label, itemStyle: { color: colorMap[d.name || d.label] || '#6B7280' } }))
    }]
  })
}

function initAssessmentBar(data) {
  if (!assessmentBarRef.value) return
  const chart = echarts.init(assessmentBarRef.value)
  charts.push(chart)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 10, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: data.map(d => d.month || d.date) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{ type: 'bar', data: data.map(d => d.count || d.value), itemStyle: { color: '#22C55E', borderRadius: [4, 4, 0, 0] } }]
  })
}

function initCollegeBar(data) {
  if (!collegeBarRef.value) return
  const chart = echarts.init(collegeBarRef.value)
  charts.push(chart)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 110, right: 10, top: 10, bottom: 10 },
    xAxis: { type: 'value', minInterval: 1 },
    yAxis: { type: 'category', data: data.map(d => d.name || d.label), axisLabel: { fontSize: 11, width: 100, overflow: 'truncate' } },
    series: [{ type: 'bar', data: data.map(d => d.count || d.value), itemStyle: { color: '#60A5FA', borderRadius: [0, 4, 4, 0] } }]
  })
}
</script>

<style scoped>
.dashboard { gap: 16px; }
.stat-card { border-radius: 8px; }
.stat-content { display: flex; justify-content: space-between; align-items: center; }
.stat-num { font-size: 30px; font-weight: 700; color: #1D2129; }
.stat-label { font-size: 13px; color: #86909C; margin-top: 4px; }
.card-title { font-weight: 600; }
</style>
