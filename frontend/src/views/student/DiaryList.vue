<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span class="card-title">我的日记</span>
        <el-button type="primary" @click="$router.push('/student/diary/edit')"><el-icon><Plus /></el-icon>写日记</el-button>
      </div>
    </template>
    <!-- 搜索 -->
    <el-form inline>
      <el-form-item><el-input v-model="query.keyword" placeholder="搜索日记" clearable @keyup.enter="loadData" /></el-form-item>
      <el-form-item><el-button type="primary" @click="loadData">搜索</el-button></el-form-item>
    </el-form>
    <el-table :data="list" stripe>
      <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
      <el-table-column label="情绪标签">
        <template #default="{ row }"><el-tag v-if="row.emotionTag" :type="emotionType(row.emotionTag)" size="small">{{ row.emotionTag }}</el-tag></template>
      </el-table-column>
      <el-table-column label="情绪评分">
        <template #default="{ row }">
          <span v-if="row.sentimentScore != null">{{ (row.sentimentScore * 100).toFixed(0) }}%</span>
        </template>
      </el-table-column>
      <el-table-column label="公开" align="center">
        <template #default="{ row }"><el-tag :type="row.isPublic ? 'success' : 'info'" size="small">{{ row.isPublic ? '是' : '否' }}</el-tag></template>
      </el-table-column>
      <el-table-column label="创建时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="120">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="$router.push('/student/diary/edit/' + row.id)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="query.page" :page-size="query.perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessageBox, ElMessage } from 'element-plus'

const list = ref([])
const total = ref(0)
const query = reactive({ keyword: '', page: 1, perPage: 10 })

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/diary/list', { params: query })
  list.value = res.data.list
  total.value = res.data.total
}

function emotionType(tag) {
  if (tag === '积极') return 'success'
  if (tag === '消极') return 'danger'
  return 'warning'
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除这篇日记？', '提示', { type: 'warning' })
  await request.delete('/diary/' + row.id)
  ElMessage.success('删除成功')
  loadData()
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
