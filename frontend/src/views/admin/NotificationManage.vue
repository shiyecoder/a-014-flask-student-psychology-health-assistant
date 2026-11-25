<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">通知管理</span>
        <el-button type="primary" @click="showSend"><el-icon><Promotion /></el-icon>发送通知</el-button>
      </div>
    </template>
    <el-table :data="list" stripe>
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="content" label="内容" show-overflow-tooltip />
      <el-table-column label="类型">
        <template #default="{ row }"><el-tag :type="typeMap[row.type]" size="small">{{ typeLabel[row.type] || row.type }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="targetName" label="接收人" />
      <el-table-column label="发送时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <el-dialog v-model="sendVisible" title="发送通知" width="600">
      <el-form :model="sendForm" label-width="80px">
        <el-form-item label="标题"><el-input v-model="sendForm.title" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="sendForm.content" type="textarea" :rows="4" /></el-form-item>
        <el-form-item label="类型">
          <el-select v-model="sendForm.type" style="width: 100%;">
            <el-option label="系统通知" value="system" /><el-option label="预约通知" value="appointment" /><el-option label="预警通知" value="alert" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标">
          <el-select v-model="sendForm.targetType" style="width: 100%;">
            <el-option label="全部学生" value="all_students" />
            <el-option label="全部咨询师" value="all_counselors" />
            <el-option label="所有用户" value="all" />
            <el-option label="指定用户" value="user" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="sendForm.targetType === 'user'" label="用户ID">
          <el-input v-model="sendForm.targetId" placeholder="输入用户ID" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="sendVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSend">发送</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessage } from 'element-plus'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 10
const sendVisible = ref(false)
const sendForm = reactive({ title: '', content: '', type: 'system', targetType: 'all_students', targetId: '' })
const typeMap = { system: '', appointment: 'success', alert: 'warning' }
const typeLabel = { system: '系统', appointment: '预约', alert: '预警' }

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/notification/admin/list', { params: { page: page.value, perPage } })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

function showSend() {
  Object.assign(sendForm, { title: '', content: '', type: 'system', targetType: 'all_students', targetId: '' })
  sendVisible.value = true
}

async function handleSend() {
  if (!sendForm.title || !sendForm.content) return ElMessage.warning('请填写标题和内容')
  await request.post('/notification/send', sendForm)
  ElMessage.success('发送成功')
  sendVisible.value = false
  loadData()
}
</script>

<style scoped>.card-title { font-weight: 600; font-size: 16px; }</style>
