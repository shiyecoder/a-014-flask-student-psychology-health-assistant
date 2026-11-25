<template>
  <!-- 通知列表（学生/咨询师共用） -->
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">消息通知</span>
        <el-button type="primary" link @click="markAllRead">全部已读</el-button>
      </div>
    </template>
    <el-table :data="list" stripe>
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="content" label="内容" show-overflow-tooltip />
      <el-table-column label="类型">
        <template #default="{ row }">
          <el-tag :type="typeMap[row.type]" size="small">{{ typeLabel[row.type] || row.type }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态">
        <template #default="{ row }">
          <el-tag :type="row.isRead ? 'info' : 'danger'" size="small">{{ row.isRead ? '已读' : '未读' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
      <el-table-column label="操作">
        <template #default="{ row }">
          <el-button v-if="!row.isRead" type="primary" link size="small" @click="markRead(row)">标记已读</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../utils/request'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 10
const typeMap = { system: '', appointment: 'success', alert: 'warning' }
const typeLabel = { system: '系统', appointment: '预约', alert: '预警' }

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/notification/list', { params: { page: page.value, perPage } })
  list.value = res.data.list
  total.value = res.data.total
}

async function markRead(row) {
  await request.put('/notification/' + row.id + '/read')
  row.isRead = 1
}

async function markAllRead() {
  await request.put('/notification/read-all')
  list.value.forEach(n => n.isRead = 1)
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
