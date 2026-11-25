<template>
  <el-card>
    <template #header><span class="card-title">学生管理</span></template>
    <el-form inline>
      <el-form-item><el-input v-model="query.keyword" placeholder="姓名/学号" clearable @keyup.enter="loadData" /></el-form-item>
      <el-form-item>
        <el-select v-model="query.college" placeholder="学院" clearable style="width: 180px;">
          <el-option v-for="c in colleges" :key="c" :label="c" :value="c" />
        </el-select>
      </el-form-item>
      <el-form-item><el-button type="primary" @click="loadData">搜索</el-button></el-form-item>
    </el-form>
    <el-table :data="list" stripe>
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="realName" label="姓名" />
      <el-table-column prop="studentNo" label="学号" />
      <el-table-column prop="college" label="学院" />
      <el-table-column prop="className" label="班级" />
      <el-table-column prop="phone" label="手机" />
      <el-table-column label="状态">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">{{ row.status === 1 ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="注册时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="120">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button :type="row.status === 1 ? 'danger' : 'success'" link size="small" @click="toggleStatus(row)">{{ row.status === 1 ? '禁用' : '启用' }}</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="query.page" :page-size="query.perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="editVisible" title="编辑学生信息" width="500">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="姓名"><el-input v-model="editForm.realName" /></el-form-item>
        <el-form-item label="手机"><el-input v-model="editForm.phone" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="editForm.email" /></el-form-item>
        <el-form-item label="学院">
          <el-select v-model="editForm.college" style="width: 100%;">
            <el-option v-for="c in colleges" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>
        <el-form-item label="班级"><el-input v-model="editForm.className" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存</el-button>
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
const query = reactive({ keyword: '', college: '', page: 1, perPage: 10 })
const colleges = ['计算机科学与技术学院', '土木工程学院', '建筑学院', '管理工程学院', '艺术学院', '外国语学院', '理学院']
const editVisible = ref(false)
const editForm = reactive({})

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/admin/students', { params: query })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

function showEdit(row) {
  Object.assign(editForm, row)
  editVisible.value = true
}

async function saveEdit() {
  await request.put('/admin/student/' + editForm.id, editForm)
  ElMessage.success('保存成功')
  editVisible.value = false
  loadData()
}

async function toggleStatus(row) {
  await request.put('/admin/student/' + row.id + '/status', { status: row.status === 1 ? 0 : 1 })
  ElMessage.success('操作成功')
  loadData()
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
