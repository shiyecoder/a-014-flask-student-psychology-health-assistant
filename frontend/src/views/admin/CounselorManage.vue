<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">咨询师管理</span>
        <el-button type="primary" @click="showAdd"><el-icon><Plus /></el-icon>添加咨询师</el-button>
      </div>
    </template>
    <el-table :data="list" stripe>
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="realName" label="姓名" />
      <el-table-column prop="staffNo" label="工号" />
      <el-table-column prop="title" label="职称" />
      <el-table-column prop="specialty" label="擅长领域" show-overflow-tooltip />
      <el-table-column prop="phone" label="手机" />
      <el-table-column label="状态">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">{{ row.status === 1 ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="130">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button :type="row.status === 1 ? 'danger' : 'success'" link size="small" @click="toggleStatus(row)">{{ row.status === 1 ? '禁用' : '启用' }}</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 添加/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="editId ? '编辑咨询师' : '添加咨询师'" width="550">
      <el-form :model="form" label-width="80px">
        <el-form-item v-if="!editId" label="用户名"><el-input v-model="form.username" /></el-form-item>
        <el-form-item v-if="!editId" label="密码"><el-input v-model="form.password" type="password" placeholder="默认 123456" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.realName" /></el-form-item>
        <el-form-item label="工号"><el-input v-model="form.staffNo" /></el-form-item>
        <el-form-item label="手机"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="职称"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="擅长领域"><el-input v-model="form.specialty" /></el-form-item>
        <el-form-item label="简介"><el-input v-model="form.bio" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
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
const dialogVisible = ref(false)
const editId = ref(null)
const form = reactive({ username: '', password: '123456', realName: '', staffNo: '', phone: '', title: '', specialty: '', bio: '' })

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/admin/counselors', { params: { page: page.value, perPage } })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

function showAdd() {
  editId.value = null
  Object.assign(form, { username: '', password: '123456', realName: '', staffNo: '', phone: '', title: '', specialty: '', bio: '' })
  dialogVisible.value = true
}

function showEdit(row) {
  editId.value = row.id
  Object.assign(form, row)
  dialogVisible.value = true
}

async function handleSave() {
  if (editId.value) {
    await request.put('/admin/counselor/' + editId.value, form)
  } else {
    await request.post('/admin/counselor', form)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  loadData()
}

async function toggleStatus(row) {
  await request.put('/admin/counselor/' + row.id + '/status', { status: row.status === 1 ? 0 : 1 })
  ElMessage.success('操作成功')
  loadData()
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
