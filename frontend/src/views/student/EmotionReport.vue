<template>
  <div class="emotion-page">
    <!-- 顶部概览条 -->
    <div class="overview-strip">
      <div class="ov-card" v-for="item in overviewCards" :key="item.label">
        <div class="ov-icon" :style="{ background: item.bg }">
          <span>{{ item.icon }}</span>
        </div>
        <div class="ov-body">
          <div class="ov-val">{{ item.value }}</div>
          <div class="ov-label">{{ item.label }}</div>
        </div>
      </div>
    </div>

    <!-- 情绪趋势 -->
    <div class="section-card trend-card">
      <div class="section-hd">
        <h3>📈 情绪趋势</h3>
        <div class="range-tabs">
          <span v-for="r in ranges" :key="r.value" :class="{ active: activeRange === r.value }" @click="switchRange(r.value)">{{ r.label }}</span>
        </div>
      </div>
      <div ref="trendRef" class="chart-area" style="height: 280px;"></div>
    </div>

    <!-- 中间行：饼图 + 日历 -->
    <div class="mid-row">
      <div class="section-card pie-card">
        <div class="section-hd"><h3>🎯 情绪分布</h3></div>
        <div ref="pieRef" style="height: 260px;"></div>
        <div class="pie-legend">
          <div class="pie-item" v-for="p in pieData" :key="p.name">
            <span class="dot" :style="{ background: p.color }"></span>
            <span class="pie-name">{{ p.name }}</span>
            <span class="pie-pct">{{ p.pct }}%</span>
          </div>
        </div>
      </div>
      <div class="section-card calendar-card">
        <div class="section-hd"><h3>📅 情绪日历</h3></div>
        <div ref="calendarRef" style="height: 300px;"></div>
      </div>
    </div>

    <!-- 月度报告 -->
    <div class="section-card report-card" v-if="report">
      <div class="section-hd"><h3>📊 月度情绪报告</h3></div>
      <div class="report-grid">
        <div class="rpt-item">
          <div class="rpt-ring" :style="ringStyle">
            <span class="rpt-ring-val">{{ avgPct }}%</span>
          </div>
          <div class="rpt-desc">平均情绪分</div>
        </div>
        <div class="rpt-detail">
          <div class="rpt-row">
            <span class="rpt-label">📝 本月日记数</span>
            <span class="rpt-value">{{ report.diaryCount }} 篇</span>
          </div>
          <div class="rpt-row">
            <span class="rpt-label">😊 最佳日期</span>
            <span class="rpt-value best">{{ report.bestDay || '—' }}</span>
          </div>
          <div class="rpt-row">
            <span class="rpt-label">😔 最低日期</span>
            <span class="rpt-value worst">{{ report.worstDay || '—' }}</span>
          </div>
          <div class="rpt-row keywords-row">
            <span class="rpt-label">🔑 高频关键词</span>
            <div class="kw-tags">
              <span class="kw-tag" v-for="(kw, i) in keywordList" :key="i">{{ kw }}</span>
              <span v-if="!keywordList.length" class="rpt-value">暂无</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick, computed } from 'vue'
import request from '../../utils/request'
import * as echarts from 'echarts'

const trendRef = ref()
const calendarRef = ref()
const pieRef = ref()
const report = ref(null)
const allData = ref([])
const activeRange = ref(30)
const ranges = [{ label: '近7天', value: 7 }, { label: '近30天', value: 30 }, { label: '全部', value: 0 }]

let trendChart = null, pieChart = null, calChart = null
const resizeHandler = () => { trendChart?.resize(); pieChart?.resize(); calChart?.resize() }

const keywordList = computed(() => {
  const kw = report.value?.keywords || []
  return kw.map(item => typeof item === 'string' ? item : item.word).filter(Boolean).slice(0, 8)
})

const avgPct = computed(() => report.value ? (report.value.avgScore * 100).toFixed(1) : '0')

const ringStyle = computed(() => {
  const pct = report.value ? report.value.avgScore * 100 : 0
  const color = pct >= 60 ? '#22C55E' : pct >= 40 ? '#F59E0B' : '#EF4444'
  return { background: `conic-gradient(${color} ${pct * 3.6}deg, #F1F5F9 0deg)` }
})

const pieData = reactive([
  { name: '积极', count: 0, pct: '0', color: '#22C55E' },
  { name: '中性', count: 0, pct: '0', color: '#F59E0B' },
  { name: '消极', count: 0, pct: '0', color: '#EF4444' }
])

const overviewCards = computed(() => {
  const total = allData.value.length
  const pos = pieData[0].count
  const neg = pieData[2].count
  const avg = report.value?.avgScore
  return [
    { icon: '📝', label: '情绪记录', value: total + ' 条', bg: 'linear-gradient(135deg,#DBEAFE,#BFDBFE)' },
    { icon: '😊', label: '积极天数', value: pos + ' 天', bg: 'linear-gradient(135deg,#DCFCE7,#BBF7D0)' },
    { icon: '😔', label: '低落天数', value: neg + ' 天', bg: 'linear-gradient(135deg,#FEE2E2,#FECACA)' },
    { icon: '📊', label: '平均分值', value: avg != null ? (avg * 100).toFixed(1) + '%' : '—', bg: 'linear-gradient(135deg,#FEF3C7,#FDE68A)' }
  ]
})

onMounted(async () => {
  await nextTick()
  try {
    const [emotionRes, calRes, reportRes] = await Promise.all([
      request.get('/diary/emotion-data'),
      request.get('/diary/emotion-calendar'),
      request.get('/diary/emotion-report')
    ])
    allData.value = emotionRes.data || []
    report.value = reportRes.data
    computePie(allData.value)
    renderTrend()
    initCalendar(calRes.data || [])
    initPie()
    window.addEventListener('resize', resizeHandler)
  } catch {}
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeHandler)
  trendChart?.dispose(); pieChart?.dispose(); calChart?.dispose()
})

function switchRange(val) {
  activeRange.value = val
  renderTrend()
}

function rangeData() {
  if (!activeRange.value) return allData.value
  const cutoff = new Date()
  cutoff.setDate(cutoff.getDate() - activeRange.value)
  return allData.value.filter(d => new Date(d.date) >= cutoff)
}

function renderTrend() {
  if (!trendRef.value) return
  const data = rangeData()
  if (!trendChart) trendChart = echarts.init(trendRef.value)
  trendChart.setOption({
    tooltip: { trigger: 'axis', formatter: ps => {
      const p = ps[0]
      return `<b>${p.axisValue}</b><br/>情绪分值：<b>${(p.value * 100).toFixed(1)}%</b>`
    }},
    grid: { left: 50, right: 24, top: 16, bottom: 30 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLabel: { fontSize: 11 }, boundaryGap: false },
    yAxis: { type: 'value', min: 0, max: 1, splitNumber: 5, axisLabel: { formatter: v => (v * 100).toFixed(0) + '%', fontSize: 11 } },
    series: [{
      type: 'line', data: data.map(d => d.score), smooth: true, symbol: 'circle', symbolSize: 6,
      lineStyle: { color: '#3B82F6', width: 2.5 },
      itemStyle: { color: '#3B82F6', borderColor: '#fff', borderWidth: 2 },
      areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(59,130,246,0.25)' }, { offset: 1, color: 'rgba(59,130,246,0.01)' }] } },
      markLine: { silent: true, data: [
        { yAxis: 0.6, lineStyle: { color: '#22C55E', type: 'dashed', width: 1 }, label: { show: false } },
        { yAxis: 0.4, lineStyle: { color: '#EF4444', type: 'dashed', width: 1 }, label: { show: false } }
      ]}
    }]
  }, true)
}

function computePie(data) {
  let pos = 0, neu = 0, neg = 0
  data.forEach(d => { if (d.score >= 0.6) pos++; else if (d.score >= 0.4) neu++; else neg++ })
  const total = data.length || 1
  pieData[0].count = pos; pieData[0].pct = (pos / total * 100).toFixed(1)
  pieData[1].count = neu; pieData[1].pct = (neu / total * 100).toFixed(1)
  pieData[2].count = neg; pieData[2].pct = (neg / total * 100).toFixed(1)
}

function initPie() {
  if (!pieRef.value) return
  pieChart = echarts.init(pieRef.value)
  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    series: [{
      type: 'pie', radius: ['48%', '75%'], center: ['50%', '50%'],
      label: { show: false }, emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: pieData.map(p => ({ value: p.count, name: p.name, itemStyle: { color: p.color } }))
    }]
  })
}

function initCalendar(data) {
  if (!calendarRef.value) return
  calChart = echarts.init(calendarRef.value)
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const rangeStr = `${year}-${month}`
  calChart.setOption({
    tooltip: { formatter: p => p.data ? `${p.data[0]}<br/>情绪分值：<b>${(p.data[1] * 100).toFixed(0)}%</b>` : '' },
    visualMap: { show: true, min: 0, max: 1, orient: 'horizontal', left: 'center', bottom: 4, itemWidth: 14, itemHeight: 100, text: ['积极', '消极'], textStyle: { fontSize: 11 }, inRange: { color: ['#FCA5A5', '#FDE68A', '#86EFAC'] } },
    calendar: { top: 20, left: 36, right: 16, bottom: 52, cellSize: ['auto', 28], range: rangeStr, itemStyle: { borderWidth: 2, borderColor: '#fff' }, dayLabel: { fontSize: 11, nameMap: 'cn' }, monthLabel: { nameMap: 'cn', fontSize: 12 }, yearLabel: { show: false }, splitLine: { show: false } },
    series: [{ type: 'heatmap', coordinateSystem: 'calendar', data: data.map(d => [d.date, d.score]), emphasis: { itemStyle: { borderColor: '#333', borderWidth: 1 } } }]
  })
}
</script>

<style scoped>
.emotion-page { display: flex; flex-direction: column; gap: 18px; }

/* 概览条 */
.overview-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.ov-card {
  display: flex; align-items: center; gap: 14px; padding: 18px 20px;
  background: #fff; border-radius: 14px; box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.ov-icon {
  width: 46px; height: 46px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
  font-size: 22px; flex-shrink: 0;
}
.ov-val { font-size: 20px; font-weight: 700; color: #1E293B; }
.ov-label { font-size: 12px; color: #94A3B8; margin-top: 2px; }

/* 通用卡片 */
.section-card {
  background: #fff; border-radius: 14px; padding: 22px 24px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.section-hd { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
.section-hd h3 { font-size: 15px; font-weight: 600; color: #1E293B; margin: 0; }

/* 日期范围切换 */
.range-tabs { display: flex; gap: 4px; background: #F1F5F9; border-radius: 8px; padding: 3px; }
.range-tabs span {
  padding: 5px 14px; border-radius: 6px; font-size: 12px; cursor: pointer;
  color: #64748B; transition: all .2s;
}
.range-tabs span.active { background: #fff; color: #3B82F6; font-weight: 600; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }

/* 中间行 */
.mid-row { display: grid; grid-template-columns: 1fr 1.3fr; gap: 18px; }

/* 饼图图例 */
.pie-legend { display: flex; justify-content: center; gap: 24px; margin-top: 8px; }
.pie-item { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #475569; }
.dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.pie-pct { font-weight: 600; color: #1E293B; }

/* 月度报告 */
.report-grid { display: flex; align-items: center; gap: 40px; }
.rpt-item { display: flex; flex-direction: column; align-items: center; gap: 10px; flex-shrink: 0; }
.rpt-ring {
  width: 110px; height: 110px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
  position: relative;
}
.rpt-ring::after {
  content: ''; position: absolute; inset: 8px; border-radius: 50%; background: #fff;
}
.rpt-ring-val {
  position: relative; z-index: 1; font-size: 22px; font-weight: 700; color: #1E293B;
}
.rpt-desc { font-size: 13px; color: #64748B; }
.rpt-detail { flex: 1; display: flex; flex-direction: column; gap: 14px; }
.rpt-row { display: flex; align-items: center; justify-content: space-between; padding: 10px 16px; background: #F8FAFC; border-radius: 10px; }
.rpt-label { font-size: 13px; color: #64748B; }
.rpt-value { font-size: 14px; font-weight: 600; color: #1E293B; }
.rpt-value.best { color: #22C55E; }
.rpt-value.worst { color: #EF4444; }
.keywords-row { flex-wrap: wrap; }
.kw-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.kw-tag {
  padding: 3px 12px; background: #EFF6FF; color: #3B82F6; border-radius: 20px;
  font-size: 12px; font-weight: 500;
}

/* 图表区 */
.chart-area { margin: 0 -8px; }

@media (max-width: 900px) {
  .overview-strip { grid-template-columns: repeat(2, 1fr); }
  .mid-row { grid-template-columns: 1fr; }
  .report-grid { flex-direction: column; }
}
</style>
