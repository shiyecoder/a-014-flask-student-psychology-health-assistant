<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">量表管理</span>
        <el-button type="primary" @click="showAdd"><el-icon><Plus /></el-icon>添加量表</el-button>
      </div>
    </template>
    <el-table :data="list" stripe>
      <el-table-column prop="name" label="量表名称" />
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column prop="questionCount" label="题目数" />
      <el-table-column label="状态">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">{{ row.status === 1 ? '启用' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="创建时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="180">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button type="success" link size="small" @click="showQuestions(row)">题目管理</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="editId ? '编辑量表' : '添加量表'" width="550">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="状态"><el-switch v-model="form.status" :active-value="1" :inactive-value="0" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- 题目管理弹窗 -->
    <el-dialog v-model="questionsVisible" :title="currentScale?.name + ' - 题目管理'" width="800">
      <div style="margin-bottom:12px;text-align:right;">
        <el-button type="primary" size="small" @click="addQuestion">添加题目</el-button>
      </div>
      <el-table :data="questions" stripe size="small">
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
        <el-table-column label="选项数">
          <template #default="{ row }">{{ parseOpts(row.options).length }}</template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="editQuestion(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="deleteQuestion(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 题目编辑子弹窗 -->
      <el-dialog v-model="qFormVisible" title="编辑题目" width="600" append-to-body>
        <el-form :model="qForm" label-width="80px">
          <el-form-item label="内容"><el-input v-model="qForm.content" type="textarea" :rows="2" /></el-form-item>
          <el-form-item label="排序"><el-input-number v-model="qForm.sortOrder" :min="1" /></el-form-item>
          <el-form-item label="选项">
            <div v-for="(opt, i) in qForm.optionList" :key="i" style="display:flex;gap:8px;margin-bottom:6px;width:100%;">
              <el-input v-model="opt.label" placeholder="选项文字" />
              <el-input-number v-model="opt.value" placeholder="分值" :min="0" style="width:120px;" />
              <el-button type="danger" link @click="qForm.optionList.splice(i, 1)"><el-icon><Delete /></el-icon></el-button>
            </div>
            <el-button size="small" @click="qForm.optionList.push({ label: '', value: 0 })">添加选项</el-button>
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="qFormVisible = false">取消</el-button>
          <el-button type="primary" @click="saveQuestion">保存</el-button>
        </template>
      </el-dialog>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessageBox, ElMessage } from 'element-plus'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 10
const dialogVisible = ref(false)
const editId = ref(null)
const form = reactive({ name: '', description: '', status: 1 })
const questionsVisible = ref(false)
const currentScale = ref(null)
const questions = ref([])
const qFormVisible = ref(false)
const qEditId = ref(null)
const qForm = reactive({ content: '', sortOrder: 1, optionList: [] })

function parseOpts(opts) {
  if (!opts) return []
  if (typeof opts === 'string') try { return JSON.parse(opts) } catch { return [] }
  return opts
}

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/scale/list', { params: { page: page.value, perPage } })
  list.value = res.data.list || res.data || []
  total.value = res.data.total || list.value.length
}

function showAdd() { editId.value = null; Object.assign(form, { name: '', description: '', status: 1 }); dialogVisible.value = true }
function showEdit(row) { editId.value = row.id; Object.assign(form, row); dialogVisible.value = true }

async function handleSave() {
  if (editId.value) await request.put('/scale/' + editId.value, form)
  else await request.post('/scale', form)
  ElMessage.success('保存成功'); dialogVisible.value = false; loadData()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除量表？', '提示', { type: 'warning' })
  await request.delete('/scale/' + row.id); ElMessage.success('删除成功'); loadData()
}

async function showQuestions(row) {
  currentScale.value = row; questionsVisible.value = true
  const res = await request.get('/scale/' + row.id + '/questions')
  questions.value = res.data || []
}

function addQuestion() {
  qEditId.value = null; Object.assign(qForm, { content: '', sortOrder: questions.value.length + 1, optionList: [{ label: '完全没有', value: 0 }, { label: '有时有', value: 1 }, { label: '经常有', value: 2 }, { label: '几乎总是', value: 3 }] })
  qFormVisible.value = true
}

function editQuestion(row) {
  qEditId.value = row.id; Object.assign(qForm, { content: row.content, sortOrder: row.sortOrder, optionList: parseOpts(row.options) })
  qFormVisible.value = true
}

async function saveQuestion() {
  const payload = { ...qForm, options: JSON.stringify(qForm.optionList), scaleId: currentScale.value.id }
  if (qEditId.value) await request.put('/scale/question/' + qEditId.value, payload)
  else await request.post('/scale/' + currentScale.value.id + '/question', payload)
  ElMessage.success('保存成功'); qFormVisible.value = false; showQuestions(currentScale.value)
}

async function deleteQuestion(row) {
  await ElMessageBox.confirm('确定删除题目？', '提示')
  await request.delete('/scale/question/' + row.id); ElMessage.success('删除成功'); showQuestions(currentScale.value)
}
</script>

<style scoped>.card-title { font-weight: 600; font-size: 16px; }</style>
