<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">重点关注</span>
        <el-button type="primary" @click="showAddDialog">手动标记</el-button>
      </div>
    </template>
    <el-form inline>
      <el-form-item>
        <el-select v-model="query.level" placeholder="预警等级" clearable style="width: 150px;">
          <el-option label="低" value="低" />
          <el-option label="中" value="中" />
          <el-option label="高" value="高" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-select v-model="query.status" placeholder="处理状态" clearable style="width: 150px;">
          <el-option label="待处理" value="pending" />
          <el-option label="已处理" value="handled" />
          <el-option label="已忽略" value="ignored" />
        </el-select>
      </el-form-item>
      <el-form-item><el-button type="primary" @click="loadData">查询</el-button></el-form-item>
    </el-form>
    <el-table :data="list" stripe>
      <el-table-column prop="studentName" label="学生" />
      <el-table-column prop="studentNo" label="学号" />
      <el-table-column label="预警等级">
        <template #default="{ row }">
          <el-tag :type="levelType(row.level)" size="small">{{ row.level }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="reason" label="预警原因" show-overflow-tooltip />
      <el-table-column label="状态">
        <template #default="{ row }">
          <el-tag :type="alertStatusType(row.status)" size="small">{{ alertStatusMap[row.status] }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="触发时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="140">
        <template #default="{ row }">
          <template v-if="row.status === 'pending'">
            <el-button type="success" link size="small" @click="handleAlert(row, 'handled')">处理</el-button>
            <el-button type="warning" link size="small" @click="handleAlert(row, 'ignored')">忽略</el-button>
          </template>
          <span v-else style="color:#86909C;font-size:12px;">{{ alertStatusMap[row.status] }}</span>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="query.page" :page-size="query.perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 手动标记重点关注弹窗 -->
    <el-dialog v-model="addVisible" title="手动标记重点关注" width="500">
      <el-form :model="addForm" label-width="80px">
        <el-form-item label="选择学生">
          <el-select v-model="addForm.studentId" filterable remote :remote-method="searchStudents" placeholder="搜索学生姓名/学号" style="width:100%;">
            <el-option v-for="s in studentOptions" :key="s.id" :label="s.realName + (s.studentNo ? ' (' + s.studentNo + ')' : '')" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="预警等级">
          <el-select v-model="addForm.level" style="width:100%;">
            <el-option label="低" value="低" />
            <el-option label="中" value="中" />
            <el-option label="高" value="高" />
          </el-select>
        </el-form-item>
        <el-form-item label="预警原因">
          <el-input v-model="addForm.reason" type="textarea" :rows="3" placeholder="请输入标记原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addVisible = false">取消</el-button>
        <el-button type="primary" :loading="adding" @click="submitAdd">确认标记</el-button>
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
const query = reactive({ level: '', status: '', page: 1, perPage: 10 })
const alertStatusMap = { pending: '待处理', handled: '已处理', ignored: '已忽略' }
const addVisible = ref(false)
const adding = ref(false)
const addForm = reactive({ studentId: null, level: '中', reason: '' })
const studentOptions = ref([])

function levelType(l) { return { '低': 'warning', '中': '', '高': 'danger' }[l] || 'info' }
function alertStatusType(s) { return { pending: 'danger', handled: 'success', ignored: 'info' }[s] || 'info' }

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/admin/alerts', { params: query })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

async function handleAlert(row, status) {
  await request.put('/admin/alert/' + row.id, { status })
  ElMessage.success('操作成功')
  loadData()
}

function showAddDialog() {
  addForm.studentId = null
  addForm.level = '中'
  addForm.reason = ''
  addVisible.value = true
}

async function searchStudents(keyword) {
  if (!keyword) return
  const res = await request.get('/admin/students', { params: { keyword, perPage: 20 } })
  studentOptions.value = res.data.list || []
}

async function submitAdd() {
  if (!addForm.studentId) return ElMessage.warning('请选择学生')
  if (!addForm.reason) return ElMessage.warning('请输入预警原因')
  adding.value = true
  try {
    await request.post('/admin/alert', addForm)
    ElMessage.success('标记成功')
    addVisible.value = false
    loadData()
  } catch {} finally { adding.value = false }
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
