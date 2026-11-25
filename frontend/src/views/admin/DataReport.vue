<template>
  <div>
    <!-- 导出工具栏 -->
    <el-card style="margin-bottom: 16px;">
      <template #header><span class="card-title">数据导出</span></template>
      <el-space wrap>
        <el-button type="primary" @click="exportData('students')">导出学生数据</el-button>
        <el-button type="success" @click="exportData('assessments')">导出测评记录</el-button>
        <el-button type="warning" @click="exportData('alerts')">导出预警记录</el-button>
        <el-button @click="exportData('appointments')">导出预约记录</el-button>
      </el-space>
    </el-card>
    <el-row :gutter="16">
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">情绪趋势统计</span></template>
          <div ref="emotionTrendRef" style="height: 320px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">测评等级分布</span></template>
          <div ref="assessLevelRef" style="height: 320px;"></div>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-top: 16px;">
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">月度咨询统计</span></template>
          <div ref="consultRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header><span class="card-title">资源使用统计</span></template>
          <div ref="resourceRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import request from '../../utils/request'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'

const emotionTrendRef = ref()
const assessLevelRef = ref()
const consultRef = ref()
const resourceRef = ref()

function exportData(type) {
  const token = localStorage.getItem('mh_token')
  const baseURL = import.meta.env.VITE_API_URL || '/api'
  const url = `${baseURL}/admin/export?type=${type}&token=${token}`
  const a = document.createElement('a')
  a.href = url
  a.download = `export_${type}.csv`
  a.click()
  ElMessage.success('正在导出...')
}

onMounted(async () => {
  await nextTick()
  try {
    const res = await request.get('/admin/statistics')
    const d = res.data || {}
    initEmotionTrend(d.emotionTrend || [])
    initAssessLevel(d.assessmentLevels || [])
    initConsult(d.consultMonthly || [])
    initResource(d.resourceStats || [])
  } catch (e) {
    console.error('[DataReport] 统计接口调用失败:', e)
    ElMessage.error('统计数据加载失败：' + (e?.response?.data?.msg || e?.message || '后端返回错误'))
  }
})

function initEmotionTrend(data) {
  if (!emotionTrendRef.value) return
  const chart = echarts.init(emotionTrendRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0 },
    grid: { left: 50, right: 20, top: 10, bottom: 40 },
    xAxis: { type: 'category', data: data.map(d => d.date) },
    yAxis: { type: 'value', min: 0, max: 1 },
    series: [
      { name: '平均情绪', type: 'line', data: data.map(d => d.avgScore), smooth: true, lineStyle: { color: '#2563EB' }, itemStyle: { color: '#2563EB' } },
      { name: '最低', type: 'line', data: data.map(d => d.minScore), lineStyle: { color: '#EF4444', type: 'dashed' }, itemStyle: { color: '#EF4444' } }
    ]
  })
  window.addEventListener('resize', () => chart.resize())
}

function initAssessLevel(data) {
  if (!assessLevelRef.value) return
  const chart = echarts.init(assessLevelRef.value)
  const colors = { '正常': '#22C55E', '轻度': '#F59E0B', '中度': '#F97316', '重度': '#EF4444' }
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['35%', '65%'],
      data: data.map(d => ({ value: d.count || d.value, name: d.name || d.label, itemStyle: { color: colors[d.name || d.label] } })),
      label: { formatter: '{b}: {c} ({d}%)' }
    }]
  })
}

function initConsult(data) {
  if (!consultRef.value) return
  const chart = echarts.init(consultRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: data.map(d => d.month) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{ type: 'bar', data: data.map(d => d.count || d.value), itemStyle: { color: '#60A5FA', borderRadius: [4, 4, 0, 0] } }]
  })
}

function initResource(data) {
  if (!resourceRef.value) return
  const chart = echarts.init(resourceRef.value)
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{ type: 'pie', radius: '60%', data: data.map(d => ({ value: d.count || d.value, name: d.name || d.label })), label: { formatter: '{b}: {c}' } }]
  })
}
</script>

<style scoped>.card-title { font-weight: 600; }</style>
