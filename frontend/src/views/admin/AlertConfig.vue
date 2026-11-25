<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">预警配置</span>
        <el-button type="primary" @click="showAdd"><el-icon><Plus /></el-icon>添加规则</el-button>
      </div>
    </template>
    <el-table :data="list" stripe>
      <el-table-column prop="name" label="规则名称" />
      <el-table-column prop="conditionDesc" label="触发条件" show-overflow-tooltip />
      <el-table-column prop="level" label="预警等级">
        <template #default="{ row }"><el-tag :type="levelType(row.level)" size="small">{{ row.level }}</el-tag></template>
      </el-table-column>
      <el-table-column label="状态">
        <template #default="{ row }"><el-switch v-model="row.enabled" :active-value="1" :inactive-value="0" @change="toggleEnabled(row)" /></template>
      </el-table-column>
      <el-table-column label="操作">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editId ? '编辑规则' : '添加规则'" width="550">
      <el-form :model="form" label-width="100px">
        <el-form-item label="规则名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="条件类型">
          <el-select v-model="form.conditionType" style="width: 100%;">
            <el-option label="情绪评分低于阈值" value="emotion_low" />
            <el-option label="连续消极天数" value="negative_days" />
            <el-option label="测评分数超标" value="assessment_high" />
          </el-select>
        </el-form-item>
        <el-form-item label="阈值"><el-input-number v-model="form.threshold" :min="0" :step="0.1" /></el-form-item>
        <el-form-item label="预警等级">
          <el-select v-model="form.level" style="width: 100%;">
            <el-option label="低" value="低" /><el-option label="中" value="中" /><el-option label="高" value="高" />
          </el-select>
        </el-form-item>
        <el-form-item label="条件描述"><el-input v-model="form.conditionDesc" type="textarea" :rows="2" /></el-form-item>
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
import { ElMessageBox, ElMessage } from 'element-plus'

const list = ref([])
const dialogVisible = ref(false)
const editId = ref(null)
const form = reactive({ name: '', conditionType: 'emotion_low', threshold: 0.3, level: '中', conditionDesc: '', enabled: 1 })

function levelType(l) { return { '低': 'warning', '中': '', '高': 'danger' }[l] || 'info' }

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/admin/alert-config')
  list.value = res.data || []
}

function showAdd() { editId.value = null; Object.assign(form, { name: '', conditionType: 'emotion_low', threshold: 0.3, level: '中', conditionDesc: '', enabled: 1 }); dialogVisible.value = true }
function showEdit(row) { editId.value = row.id; Object.assign(form, row); dialogVisible.value = true }

async function handleSave() {
  if (editId.value) await request.put('/admin/alert-config/' + editId.value, form)
  else await request.post('/admin/alert-config', form)
  ElMessage.success('保存成功'); dialogVisible.value = false; loadData()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除？', '提示'); await request.delete('/admin/alert-config/' + row.id); ElMessage.success('删除成功'); loadData()
}

async function toggleEnabled(row) {
  await request.put('/admin/alert-config/' + row.id, { enabled: row.enabled })
}
</script>

<style scoped>.card-title { font-weight: 600; font-size: 16px; }</style>
