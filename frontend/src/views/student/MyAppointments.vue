<template>
  <el-card>
    <template #header><span class="card-title">我的预约</span></template>
    <el-form inline>
      <el-form-item>
        <el-select v-model="query.status" placeholder="预约状态" clearable style="width: 150px;">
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
      <el-table-column prop="counselorName" label="咨询师" />
      <el-table-column label="预约日期">
        <template #default="{ row }">{{ $formatTime(row.appointmentDate, 'YYYY-MM-DD') }}</template>
      </el-table-column>
      <el-table-column prop="timeSlot" label="时间段" />
      <el-table-column prop="reason" label="原因" show-overflow-tooltip />
      <el-table-column label="状态">
        <template #default="{ row }"><el-tag :type="statusType(row.status)" size="small">{{ statusMap[row.status] }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" min-width="120">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" type="danger" link size="small" @click="handleCancel(row)">取消</el-button>
          <el-button v-if="row.status === 'completed' && !row.feedback" type="primary" link size="small" @click="showFeedback(row)">评价</el-button>
          <span v-if="row.status === 'completed' && row.feedback" style="color:#86909C;font-size:12px;">已评价</span>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="query.page" :page-size="query.perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 评价弹窗 -->
    <el-dialog v-model="feedbackVisible" title="咨询评价" width="500">
      <el-form :model="feedbackForm" label-width="80px">
        <el-form-item label="评分"><el-rate v-model="feedbackForm.rating" /></el-form-item>
        <el-form-item label="评价"><el-input v-model="feedbackForm.content" type="textarea" :rows="4" placeholder="请分享您的咨询感受" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="feedbackVisible = false">取消</el-button>
        <el-button type="primary" @click="submitFeedback">提交</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessageBox, ElMessage } from 'element-plus'

const list = ref([])
const total = ref(0)
const query = reactive({ status: '', page: 1, perPage: 10 })
const feedbackVisible = ref(false)
const feedbackForm = reactive({ id: null, rating: 5, content: '' })
const statusMap = { pending: '待确认', confirmed: '已确认', completed: '已完成', cancelled: '已取消', rejected: '已拒绝' }

function statusType(s) {
  const m = { pending: 'warning', confirmed: 'primary', completed: 'success', cancelled: 'info', rejected: 'danger' }
  return m[s] || 'info'
}

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/appointment/my', { params: query })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

async function handleCancel(row) {
  await ElMessageBox.confirm('确定取消此预约？', '提示', { type: 'warning' })
  await request.put('/appointment/' + row.id + '/cancel')
  ElMessage.success('已取消')
  loadData()
}

function showFeedback(row) {
  feedbackForm.id = row.id
  feedbackForm.rating = 5
  feedbackForm.content = ''
  feedbackVisible.value = true
}

async function submitFeedback() {
  await request.post('/appointment/' + feedbackForm.id + '/feedback', { rating: feedbackForm.rating, content: feedbackForm.content })
  ElMessage.success('评价成功')
  feedbackVisible.value = false
  loadData()
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
