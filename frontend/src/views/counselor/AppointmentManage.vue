<template>
  <el-card>
    <template #header><span class="card-title">预约管理</span></template>
    <el-form inline>
      <el-form-item>
        <el-select v-model="query.status" placeholder="状态筛选" clearable style="width: 150px;">
          <el-option label="待确认" value="pending" />
          <el-option label="已确认" value="confirmed" />
          <el-option label="已完成" value="completed" />
          <el-option label="已取消" value="cancelled" />
          <el-option label="已拒绝" value="rejected" />
        </el-select>
      </el-form-item>
      <el-form-item><el-button type="primary" @click="loadData">查询</el-button></el-form-item>
    </el-form>
    <el-table :data="list" stripe>
      <el-table-column prop="studentName" label="学生" />
      <el-table-column label="预约日期">
        <template #default="{ row }">{{ $formatTime(row.appointmentDate, 'YYYY-MM-DD') }}</template>
      </el-table-column>
      <el-table-column prop="timeSlot" label="时间段" />
      <el-table-column prop="reason" label="咨询原因" show-overflow-tooltip />
      <el-table-column label="状态">
        <template #default="{ row }"><el-tag :type="statusType(row.status)" size="small">{{ statusMap[row.status] }}</el-tag></template>
      </el-table-column>
      <el-table-column label="创建时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="160">
        <template #default="{ row }">
          <template v-if="row.status === 'pending'">
            <el-button type="success" link size="small" @click="handleConfirm(row)">确认</el-button>
            <el-button type="danger" link size="small" @click="handleReject(row)">拒绝</el-button>
          </template>
          <el-button v-if="row.status === 'confirmed'" type="primary" link size="small" @click="handleComplete(row)">完成</el-button>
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
const query = reactive({ status: '', page: 1, perPage: 10 })
const statusMap = { pending: '待确认', confirmed: '已确认', completed: '已完成', cancelled: '已取消', rejected: '已拒绝' }

function statusType(s) {
  return { pending: 'warning', confirmed: 'primary', completed: 'success', cancelled: 'info', rejected: 'danger' }[s] || 'info'
}

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/appointment/my', { params: query })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

async function handleConfirm(row) {
  await request.put('/appointment/' + row.id + '/confirm')
  ElMessage.success('已确认')
  loadData()
}

async function handleReject(row) {
  const { value } = await ElMessageBox.prompt('请输入拒绝原因', '拒绝预约', { inputType: 'textarea' })
  await request.put('/appointment/' + row.id + '/reject', { reason: value })
  ElMessage.success('已拒绝')
  loadData()
}

async function handleComplete(row) {
  await request.put('/appointment/' + row.id + '/complete')
  ElMessage.success('已完成')
  loadData()
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
