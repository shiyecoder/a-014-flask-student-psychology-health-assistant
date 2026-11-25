<template>
  <el-card>
    <template #header><span class="card-title">学生档案</span></template>
    <el-form inline>
      <el-form-item><el-input v-model="keyword" placeholder="搜索学生姓名/学号" clearable @keyup.enter="loadData" /></el-form-item>
      <el-form-item><el-button type="primary" @click="loadData">搜索</el-button></el-form-item>
    </el-form>
    <el-table :data="list" stripe>
      <el-table-column prop="realName" label="姓名" />
      <el-table-column prop="studentNo" label="学号" />
      <el-table-column prop="college" label="学院" />
      <el-table-column prop="className" label="班级" />
      <el-table-column label="最近情绪">
        <template #default="{ row }">
          <el-tag v-if="row.latestEmotion" :type="emotionType(row.latestEmotion)" size="small">{{ row.latestEmotion }}</el-tag>
          <span v-else style="color:#86909C;">无数据</span>
        </template>
      </el-table-column>
      <el-table-column label="操作">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showDetail(row)">查看详情</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 学生详情弹窗 -->
    <el-dialog v-model="detailVisible" :title="currentStudent?.realName + ' 的档案'" width="700">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="姓名">{{ currentStudent?.realName }}</el-descriptions-item>
        <el-descriptions-item label="学号">{{ currentStudent?.studentNo }}</el-descriptions-item>
        <el-descriptions-item label="学院">{{ currentStudent?.college }}</el-descriptions-item>
        <el-descriptions-item label="班级">{{ currentStudent?.className }}</el-descriptions-item>
        <el-descriptions-item label="手机">{{ currentStudent?.phone || '未填写' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ currentStudent?.email || '未填写' }}</el-descriptions-item>
      </el-descriptions>
      <h4 style="margin: 16px 0 8px;">测评记录</h4>
      <el-table :data="assessments" stripe size="small">
        <el-table-column prop="scaleName" label="量表" />
        <el-table-column prop="totalScore" label="总分" />
        <el-table-column prop="level" label="等级" />
        <el-table-column label="时间">
          <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
        </el-table-column>
      </el-table>
      <h4 style="margin: 16px 0 8px;">近期情绪</h4>
      <div ref="emotionDetailRef" style="height: 200px;"></div>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import request from '../../utils/request'
import * as echarts from 'echarts'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 10
const keyword = ref('')
const detailVisible = ref(false)
const currentStudent = ref(null)
const assessments = ref([])
const emotionDetailRef = ref()

function emotionType(tag) {
  if (tag === '积极') return 'success'
  if (tag === '消极') return 'danger'
  return 'warning'
}

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/dashboard/counselor/students', { params: { page: page.value, perPage, keyword: keyword.value } })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

async function showDetail(row) {
  currentStudent.value = row
  detailVisible.value = true
  // 加载测评记录和情绪数据（使用管理后台接口）
  try {
    const aRes = await request.get('/admin/student/' + row.id + '/assessments')
    assessments.value = aRes.data || []
  } catch { assessments.value = [] }
  await nextTick()
  try {
    const eRes = await request.get('/admin/student/' + row.id + '/emotions')
    initEmotionChart(eRes.data || [])
  } catch {}
}

function initEmotionChart(data) {
  if (!emotionDetailRef.value) return
  const chart = echarts.init(emotionDetailRef.value)
  chart.setOption({
    grid: { left: 40, right: 10, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: data.map(d => d.date) },
    yAxis: { type: 'value', min: 0, max: 1 },
    series: [{ type: 'line', data: data.map(d => d.score), smooth: true, lineStyle: { color: '#2563EB' }, itemStyle: { color: '#2563EB' } }]
  })
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
