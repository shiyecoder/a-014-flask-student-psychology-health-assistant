<template>
  <div class="student-home">
    <!-- 欢迎横幅 -->
    <div class="welcome-banner">
      <div class="welcome-content">
        <h2>{{ greeting }}，{{ userStore.userInfo.realName || '同学' }} 👋</h2>
        <p class="welcome-desc">今天是 {{ today }}，{{ motivationalText }}</p>
        <div class="welcome-tags">
          <el-tag v-if="dashData.diaryStreak > 0" type="success" effect="plain" round>
            <el-icon><Finished /></el-icon> 已连续写日记 {{ dashData.diaryStreak }} 天
          </el-tag>
          <el-tag v-if="dashData.unreadCount > 0" type="warning" effect="plain" round>
            <el-icon><Bell /></el-icon> {{ dashData.unreadCount }} 条未读消息
          </el-tag>
        </div>
      </div>
    </div>

    <!-- 统计卡片 + 快捷操作 合并条 -->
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

    <!-- 主内容区 - 两列 -->
    <div class="main-grid">
      <!-- 情绪趋势 -->
      <el-card class="section-card chart-card">
        <template #header>
          <div class="card-header">
            <span class="card-title">📈 近期情绪趋势</span>
            <el-tag v-if="dashData.avgEmotion !== null" size="small" :type="emotionTagType" effect="plain">
              近7天均值：{{ (dashData.avgEmotion * 100).toFixed(0) }}%
            </el-tag>
          </div>
        </template>
        <div ref="emotionChartRef" style="height: 260px;"></div>
      </el-card>

      <!-- 最近日记 -->
      <el-card class="section-card diary-card">
        <template #header>
          <div class="card-header">
            <span class="card-title">📝 最近日记</span>
            <el-button type="primary" link @click="$router.push('/student/diary')">查看全部</el-button>
          </div>
        </template>
        <div v-if="dashData.recentDiaries && dashData.recentDiaries.length" class="diary-list">
          <div v-for="d in dashData.recentDiaries" :key="d.id" class="diary-item" @click="$router.push('/student/diary')">
            <span class="mood-emoji">{{ moodEmoji(d.moodTag) }}</span>
            <div class="diary-info">
              <div class="diary-title">{{ d.title || '无标题' }}</div>
              <div class="diary-meta">
                <span>{{ d.date }}</span>
                <el-tag v-if="d.emotionType" :type="emotionType(d.emotionType)" size="small" effect="plain">
                  {{ emotionLabel(d.emotionType) }}
                </el-tag>
              </div>
            </div>
            <span v-if="d.score !== null" class="diary-score" :style="{ background: scoreBg(d.score), color: scoreColor(d.score) }">
              {{ (d.score * 100).toFixed(0) }}分
            </span>
          </div>
        </div>
        <el-empty v-else description="还没有日记，快去记录心情吧" :image-size="60">
          <el-button type="primary" size="small" @click="$router.push('/student/diary/edit')">写第一篇日记</el-button>
        </el-empty>
      </el-card>
    </div>

    <!-- 底部三栏 -->
    <div class="bottom-grid">
      <!-- 即将到来的预约 -->
      <el-card class="section-card">
        <template #header>
          <div class="card-header">
            <span class="card-title">📅 我的预约</span>
            <el-button type="primary" link @click="$router.push('/student/appointment')">全部</el-button>
          </div>
        </template>
        <div v-if="dashData.upcomingAppointments && dashData.upcomingAppointments.length">
          <div v-for="a in dashData.upcomingAppointments" :key="a.id" class="appt-item">
            <div class="appt-date-badge">
              <span class="appt-day">{{ a.date ? a.date.slice(8) : '' }}</span>
              <span class="appt-mon">{{ a.date ? a.date.slice(5, 7) + '月' : '' }}</span>
            </div>
            <div class="appt-info">
              <div class="appt-name">{{ a.counselorName }}</div>
              <div class="appt-time">{{ a.time }}</div>
            </div>
            <el-tag :type="a.status === 'confirmed' ? 'success' : 'warning'" size="small" effect="plain">
              {{ a.status === 'confirmed' ? '已确认' : '待确认' }}
            </el-tag>
          </div>
        </div>
        <el-empty v-else description="暂无待处理预约" :image-size="50" />
      </el-card>

      <!-- 最近测评 -->
      <el-card class="section-card">
        <template #header>
          <div class="card-header">
            <span class="card-title">📊 最近测评</span>
            <el-button type="primary" link @click="$router.push('/student/scale')">去测评</el-button>
          </div>
        </template>
        <div v-if="dashData.lastAssessment" class="last-assess">
          <div class="assess-scale">{{ dashData.lastAssessment.scaleName }}</div>
          <div class="assess-detail">
            <span>得分：<strong>{{ dashData.lastAssessment.score }}</strong></span>
            <span class="assess-date">{{ dashData.lastAssessment.date }}</span>
          </div>
          <el-button type="primary" size="small" plain
            @click="$router.push('/student/assessment/' + dashData.lastAssessment.id)">查看报告</el-button>
        </div>
        <div v-else class="assess-empty">
          <p>还没有做过测评</p>
          <el-button type="primary" size="small" @click="$router.push('/student/scale')">开始测评</el-button>
        </div>
      </el-card>

      <!-- 推荐资源 -->
      <el-card class="section-card">
        <template #header>
          <div class="card-header">
            <span class="card-title">📚 推荐资源</span>
            <el-button type="primary" link @click="$router.push('/student/resource')">查看全部</el-button>
          </div>
        </template>
        <div v-if="resources.length" class="resource-list">
          <div v-for="r in resources" :key="r.id" class="resource-item" @click="$router.push('/student/resource/' + r.id)">
            <div class="resource-tag" :class="'rt-' + r.type">{{ resourceTypeLabel(r.type) }}</div>
            <div class="resource-info">
              <div class="resource-title">{{ r.title }}</div>
              <div class="resource-cat">{{ r.category }}</div>
            </div>
            <el-button type="primary" link @click.stop="$router.push('/student/resource/' + r.id)">详情</el-button>
          </div>
        </div>
        <el-empty v-else description="暂无推荐" :image-size="50" />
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

const userStore = useUserStore()
const emotionChartRef = ref()
let chartInstance = null
const resources = ref([])
const dashData = ref({
  diaryCount: 0, assessmentCount: 0, appointmentCount: 0,
  unreadCount: 0, avgEmotion: null, recentDiaries: [],
  upcomingAppointments: [], availableScales: 0, lastAssessment: null,
  monthDiaryCount: 0, diaryStreak: 0
})

const today = computed(() => formatTime(new Date(), 'YYYY-MM-DD'))
const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 12) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const motivationalTexts = [
  '请关注您的身心健康',
  '好好照顾自己的情绪',
  '每一天都是新的开始',
  '记得给自己一个微笑',
  '身心健康是最大的财富'
]
const motivationalText = computed(() => motivationalTexts[new Date().getDay() % motivationalTexts.length])

const emotionTagType = computed(() => {
  const v = dashData.value.avgEmotion
  if (v === null) return 'info'
  if (v > 0.6) return 'success'
  if (v < 0.4) return 'danger'
  return 'warning'
})

const statCards = computed(() => [
  { label: '日记篇数', value: dashData.value.diaryCount, icon: 'Notebook', color: '#3B82F6', bg: '#EFF6FF' },
  { label: '测评次数', value: dashData.value.assessmentCount, icon: 'DataAnalysis', color: '#8B5CF6', bg: '#F5F3FF' },
  { label: '咨询预约', value: dashData.value.appointmentCount, icon: 'Calendar', color: '#F59E0B', bg: '#FEF3C7' },
  { label: '可用量表', value: dashData.value.availableScales, icon: 'Document', color: '#22C55E', bg: '#F0FDF4' }
])

const quickActions = [
  { label: '写日记', icon: 'EditPen', color: '#3B82F6', bg: '#EFF6FF', path: '/student/diary/edit' },
  { label: '心理测评', icon: 'Document', color: '#22C55E', bg: '#F0FDF4', path: '/student/scale' },
  { label: '预约咨询', icon: 'ChatDotSquare', color: '#F59E0B', bg: '#FEF3C7', path: '/student/counselor' },
  { label: '情绪报告', icon: 'DataLine', color: '#EC4899', bg: '#FDF2F8', path: '/student/emotion' },
  { label: '日记广场', icon: 'ChatSquare', color: '#8B5CF6', bg: '#F5F3FF', path: '/student/diary/square' },
  { label: '测评记录', icon: 'Histogram', color: '#10B981', bg: '#ECFDF5', path: '/student/assessment/history' },
]

function moodEmoji(tag) {
  const map = { '开心': '😊', '平静': '😌', '难过': '😢', '焦虑': '😰', '愤怒': '😠', '惊喜': '😲', '疲惫': '😴', '感恩': '🙏' }
  return map[tag] || '📝'
}

function emotionType(t) {
  if (t === 'positive') return 'success'
  if (t === 'negative') return 'danger'
  return 'warning'
}

function emotionLabel(t) {
  return { 'positive': '积极', 'negative': '消极', 'neutral': '中性' }[t] || t
}

function scoreColor(score) {
  if (score > 0.6) return '#22C55E'
  if (score < 0.4) return '#EF4444'
  return '#F59E0B'
}

function scoreBg(score) {
  if (score > 0.6) return '#F0FDF4'
  if (score < 0.4) return '#FEF2F2'
  return '#FFFBEB'
}

function resourceTypeLabel(type) {
  return { article: '文章', music: '音频', video: '视频', tip: '技巧' }[type] || type
}

onMounted(async () => {
  const [dashRes, emotionRes, resourceRes] = await Promise.allSettled([
    request.get('/dashboard/student'),
    request.get('/diary/emotion-data'),
    request.get('/resource/recommend')
  ])
  if (dashRes.status === 'fulfilled' && dashRes.value.data) {
    dashData.value = { ...dashData.value, ...dashRes.value.data }
  }
  if (resourceRes.status === 'fulfilled' && resourceRes.value.data) {
    const list = resourceRes.value.data.resources || resourceRes.value.data
    resources.value = (Array.isArray(list) ? list : []).slice(0, 5)
  }
  await nextTick()
  if (emotionRes.status === 'fulfilled') {
    initChart(emotionRes.value.data || [])
  }
})

function handleResize() { chartInstance?.resize() }

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
})

function initChart(data) {
  if (!emotionChartRef.value || !data.length) return
  chartInstance = echarts.init(emotionChartRef.value)
  chartInstance.setOption({
    tooltip: {
      trigger: 'axis',
      formatter(params) {
        const p = params[0]
        return `${p.axisValue}<br/>情绪分数：<b>${(p.value * 100).toFixed(0)}%</b>`
      }
    },
    grid: { left: 48, right: 20, top: 20, bottom: 30 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLabel: { fontSize: 11 }, boundaryGap: false },
    yAxis: { type: 'value', min: 0, max: 1, splitNumber: 5, axisLabel: { formatter: v => (v * 100).toFixed(0) + '%' } },
    series: [{
      type: 'line', data: data.map(d => d.score), smooth: true, symbol: 'circle', symbolSize: 7,
      lineStyle: { color: '#3B82F6', width: 2.5 },
      itemStyle: { color: '#3B82F6', borderWidth: 2, borderColor: '#fff' },
      areaStyle: {
        color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{ offset: 0, color: 'rgba(59,130,246,0.18)' }, { offset: 1, color: 'rgba(59,130,246,0.01)' }]
        }
      },
      markLine: {
        silent: true,
        data: [{ yAxis: 0.6, lineStyle: { color: '#22C55E', type: 'dashed', opacity: 0.5 } },
               { yAxis: 0.4, lineStyle: { color: '#EF4444', type: 'dashed', opacity: 0.5 } }],
        label: { show: false }
      }
    }]
  })
  window.addEventListener('resize', handleResize)
}
</script>

<style scoped>
.student-home { display: flex; flex-direction: column; gap: 16px; padding-bottom: 24px; }

/* 欢迎横幅 */
.welcome-banner {
  padding: 28px 32px; border-radius: 16px;
  background: linear-gradient(135deg, #3B82F6 0%, #6366F1 50%, #8B5CF6 100%);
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

/* 统计条 */
.stat-strip {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;
}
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

/* 主内容两列 */
.main-grid {
  display: grid; grid-template-columns: 1.4fr 1fr; gap: 16px;
}

/* 底部三栏 */
.bottom-grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
}

/* 通用卡片 */
.section-card { border-radius: 12px; }
.section-card :deep(.el-card__header) { padding: 14px 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.card-title { font-weight: 600; font-size: 15px; color: #1D2129; }

/* 日记列表 */
.diary-list { display: flex; flex-direction: column; gap: 10px; }
.diary-item {
  display: flex; align-items: center; gap: 12px;
  padding: 10px 12px; border-radius: 10px;
  background: #FAFBFC; cursor: pointer; transition: all 0.2s ease;
}
.diary-item:hover { background: #F0F5FF; }
.mood-emoji { font-size: 26px; flex-shrink: 0; }
.diary-info { flex: 1; min-width: 0; }
.diary-title { font-size: 14px; font-weight: 500; color: #1D2129; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.diary-meta { display: flex; align-items: center; gap: 8px; margin-top: 3px; font-size: 12px; color: #86909C; }
.diary-score {
  flex-shrink: 0; font-size: 12px; font-weight: 600;
  padding: 4px 10px; border-radius: 8px; white-space: nowrap;
}

/* 预约项 */
.appt-item { display: flex; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid #F2F3F5; }
.appt-item:last-child { border-bottom: none; }
.appt-date-badge {
  width: 42px; height: 48px; border-radius: 10px; background: #EFF6FF;
  display: flex; flex-direction: column; align-items: center; justify-content: center; flex-shrink: 0;
}
.appt-day { font-size: 18px; font-weight: 700; color: #3B82F6; line-height: 1; }
.appt-mon { font-size: 11px; color: #86909C; }
.appt-info { flex: 1; min-width: 0; }
.appt-name { font-size: 14px; font-weight: 500; color: #1D2129; }
.appt-time { font-size: 12px; color: #86909C; margin-top: 2px; }

/* 最近测评 */
.last-assess { text-align: center; padding: 10px 0; }
.assess-scale { font-size: 16px; font-weight: 600; color: #1D2129; }
.assess-detail { margin: 8px 0 12px; font-size: 13px; color: #86909C; display: flex; justify-content: center; gap: 16px; }
.assess-date { color: #C0C4CC; }
.assess-empty { text-align: center; padding: 10px 0; }
.assess-empty p { color: #86909C; font-size: 13px; margin-bottom: 10px; }

/* 推荐资源 */
.resource-list { display: flex; flex-direction: column; gap: 8px; }
.resource-item {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 10px; border-radius: 8px; cursor: default;
  transition: background 0.2s;
}
.resource-item:hover { background: #F7F8FA; }
.resource-tag {
  font-size: 11px; padding: 2px 8px; border-radius: 6px; flex-shrink: 0; font-weight: 600;
}
.rt-article { background: #EFF6FF; color: #3B82F6; }
.rt-music { background: #FDF2F8; color: #EC4899; }
.rt-video { background: #FEF3C7; color: #F59E0B; }
.rt-tip { background: #ECFDF5; color: #10B981; }
.rt-link { background: #F5F3FF; color: #8B5CF6; }
.resource-info { flex: 1; min-width: 0; }
.resource-title { font-size: 13px; font-weight: 500; color: #1D2129; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.resource-cat { font-size: 11px; color: #A0A4AA; margin-top: 2px; }
</style>
