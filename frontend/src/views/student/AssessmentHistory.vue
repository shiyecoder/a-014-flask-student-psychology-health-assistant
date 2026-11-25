<template>
  <div>
    <!-- 测评趋势图 -->
    <el-card v-if="list.length > 1" style="margin-bottom: 16px;">
      <template #header><span class="card-title">测评趋势对比</span></template>
      <div ref="trendRef" style="height: 280px;"></div>
    </el-card>

    <el-card>
      <template #header><span class="card-title">测评历史</span></template>
      <el-table :data="list" stripe>
        <el-table-column prop="scaleName" label="量表名称" />
        <el-table-column prop="totalScore" label="总分" />
        <el-table-column label="等级">
          <template #default="{ row }"><el-tag :type="levelType(row.level)" size="small">{{ row.level }}</el-tag></template>
        </el-table-column>
        <el-table-column label="测评时间">
          <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="$router.push('/student/assessment/' + row.id)">查看报告</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top:16px;display:flex;justify-content:flex-end;">
        <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import request from '../../utils/request'
import * as echarts from 'echarts'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 10
const trendRef = ref()
let trendChart = null
const resizeHandler = () => trendChart?.resize()

onMounted(() => loadData())
onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeHandler)
  trendChart?.dispose()
})

async function loadData() {
  const res = await request.get('/scale/assessment/history', { params: { page: page.value, perPage } })
  list.value = res.data.list || []
  total.value = res.data.total || 0
  if (list.value.length > 1) {
    await nextTick()
    initTrendChart()
  }
}

function initTrendChart() {
  if (!trendRef.value) return
  // 按时间正序排列
  const sorted = [...list.value].reverse()
  if (!trendChart) {
    trendChart = echarts.init(trendRef.value)
    window.addEventListener('resize', resizeHandler)
  }
  trendChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 50, right: 20, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: sorted.map(a => (a.createdAt || '').slice(0, 10)), axisLabel: { fontSize: 11 } },
    yAxis: { type: 'value', name: '总分' },
    series: [{
      type: 'line', data: sorted.map(a => a.totalScore), smooth: true,
      lineStyle: { color: '#2563EB', width: 2 },
      itemStyle: { color: '#2563EB' },
      areaStyle: { color: 'rgba(37,99,235,0.08)' },
      markLine: { silent: true, data: [{ type: 'average', name: '平均', lineStyle: { color: '#F59E0B', type: 'dashed' } }] }
    }]
  })
}

function levelType(level) {
  if (level === '正常') return 'success'
  if (level === '轻度') return 'warning'
  return 'danger'
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
