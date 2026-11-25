<template>
  <div class="report-page">
    <el-card>
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span class="card-title">测评报告</span>
          <el-button @click="$router.back()">返回</el-button>
        </div>
      </template>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="量表名称">{{ data.scaleName }}</el-descriptions-item>
        <el-descriptions-item label="测评时间">{{ $formatTime(data.createdAt) }}</el-descriptions-item>
        <el-descriptions-item label="总分">{{ data.totalScore }}</el-descriptions-item>
        <el-descriptions-item label="评估等级"><el-tag :type="levelType(data.level)">{{ data.level }}</el-tag></el-descriptions-item>
      </el-descriptions>

      <!-- 因子分雷达图 + 各题得分柱状图 -->
      <div class="chart-row">
        <div v-if="hasFactorScores" class="chart-box">
          <div ref="radarRef" style="height: 340px;"></div>
        </div>
        <div class="chart-box">
          <div ref="chartRef" style="height: 340px;"></div>
        </div>
      </div>

      <!-- 因子分详情表格 -->
      <el-card v-if="hasFactorScores" style="margin-top: 16px;" shadow="never">
        <template #header><span style="font-weight:600;">因子分详情</span></template>
        <el-table :data="factorList" stripe size="small">
          <el-table-column prop="name" label="因子名称" />
          <el-table-column prop="score" label="得分" width="100" />
          <el-table-column label="评价" width="120">
            <template #default="{ row }">
              <el-tag :type="factorLevel(row.score)" size="small">{{ factorLevelText(row.score) }}</el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <!-- 建议 -->
      <el-card v-if="data.suggestion" style="margin-top: 16px;" shadow="never">
        <template #header><span style="font-weight:600;">评估建议</span></template>
        <p style="line-height: 1.8;">{{ data.suggestion }}</p>
      </el-card>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import request from '../../utils/request'
import * as echarts from 'echarts'

const route = useRoute()
const data = ref({})
const chartRef = ref()
const radarRef = ref()
let barChart = null
let radarChart = null
const resizeHandler = () => { barChart?.resize(); radarChart?.resize() }

const hasFactorScores = computed(() => {
  const fs = data.value.factorScores
  return fs && typeof fs === 'object' && Object.keys(fs).length > 0
})

const factorList = computed(() => {
  const fs = data.value.factorScores || {}
  return Object.entries(fs).map(([name, score]) => ({ name, score: typeof score === 'number' ? score.toFixed(2) : score }))
})

onMounted(async () => {
  const res = await request.get('/scale/assessment/' + route.params.id)
  data.value = res.data
  await nextTick()
  initBarChart(res.data)
  if (res.data.factorScores && Object.keys(res.data.factorScores).length > 0) {
    initRadarChart(res.data.factorScores)
  }
  window.addEventListener('resize', resizeHandler)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeHandler)
  barChart?.dispose(); radarChart?.dispose()
})

function levelType(level) {
  if (level === '正常') return 'success'
  if (level === '轻度') return 'warning'
  return 'danger'
}

function factorLevel(score) {
  const s = parseFloat(score)
  if (s < 1.5) return 'success'
  if (s < 2.5) return 'warning'
  return 'danger'
}
function factorLevelText(score) {
  const s = parseFloat(score)
  if (s < 1.5) return '正常'
  if (s < 2.5) return '轻度'
  if (s < 3.5) return '中度'
  return '重度'
}

function initRadarChart(factorScores) {
  if (!radarRef.value) return
  const factors = Object.keys(factorScores)
  const values = Object.values(factorScores)
  const maxVal = Math.max(5, ...values.map(v => Math.ceil(v)))
  radarChart = echarts.init(radarRef.value)
  radarChart.setOption({
    title: { text: '因子分雷达图', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: {},
    radar: {
      indicator: factors.map(f => ({ name: f, max: maxVal })),
      shape: 'circle',
      splitNumber: 4,
      axisName: { fontSize: 11, color: '#4E5969' }
    },
    series: [{
      type: 'radar',
      data: [{
        value: values,
        name: '因子得分',
        areaStyle: { color: 'rgba(37,99,235,0.15)' },
        lineStyle: { color: '#2563EB' },
        itemStyle: { color: '#2563EB' }
      }]
    }]
  })
}

function initBarChart(d) {
  if (!chartRef.value) return
  const answers = Array.isArray(d.answerList)
    ? d.answerList
    : Array.isArray(d.answers)
      ? d.answers
      : Object.keys(d.answers || {}).sort((a, b) => Number(a) - Number(b)).map(key => ({ questionNo: key, answer: d.answers[key] }))
  barChart = echarts.init(chartRef.value)
  barChart.setOption({
    title: { text: '各题得分', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 40, bottom: 30 },
    xAxis: { type: 'category', data: answers.map((item, i) => '第' + (item.questionNo || i + 1) + '题') },
    yAxis: { type: 'value' },
    series: [{ type: 'bar', data: answers.map(a => a.score || a.answer || 0), itemStyle: { color: '#2563EB', borderRadius: [4, 4, 0, 0] } }]
  })
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
.chart-row { display: flex; gap: 16px; margin-top: 24px; }
.chart-box { flex: 1; min-width: 0; }
</style>
