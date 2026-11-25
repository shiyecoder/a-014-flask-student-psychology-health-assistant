<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">我的排班</span>
        <el-button type="primary" @click="showAdd"><el-icon><Plus /></el-icon>添加排班</el-button>
      </div>
    </template>
    <el-table :data="list" stripe>
      <el-table-column label="星期">
        <template #default="{ row }">{{ weekdays[row.weekday] }}</template>
      </el-table-column>
      <el-table-column prop="startTime" label="开始时间" />
      <el-table-column prop="endTime" label="结束时间" />
      <el-table-column prop="maxSlots" label="最大预约数" />
      <el-table-column label="操作">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editId ? '编辑排班' : '添加排班'" width="500">
      <el-form :model="form" label-width="100px">
        <el-form-item label="星期">
          <el-select v-model="form.weekday" style="width: 100%;">
            <el-option v-for="(label, val) in weekdays" :key="val" :label="label" :value="Number(val)" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间"><el-time-select v-model="form.startTime" start="08:00" step="00:30" end="20:00" placeholder="选择开始时间" style="width:100%;" /></el-form-item>
        <el-form-item label="结束时间"><el-time-select v-model="form.endTime" :start="form.startTime || '08:00'" step="00:30" end="21:00" placeholder="选择结束时间" style="width:100%;" /></el-form-item>
        <el-form-item label="最大预约数"><el-input-number v-model="form.maxSlots" :min="1" :max="20" /></el-form-item>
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
const form = reactive({ weekday: 1, startTime: '', endTime: '', maxSlots: 5 })
const weekdays = { 1: '周一', 2: '周二', 3: '周三', 4: '周四', 5: '周五', 6: '周六', 7: '周日' }

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/appointment/schedule/my')
  list.value = res.data || []
}

function showAdd() {
  editId.value = null
  Object.assign(form, { weekday: 1, startTime: '', endTime: '', maxSlots: 5 })
  dialogVisible.value = true
}

function showEdit(row) {
  editId.value = row.id
  Object.assign(form, row)
  dialogVisible.value = true
}

async function handleSave() {
  if (editId.value) {
    await request.put('/appointment/schedule/' + editId.value, form)
  } else {
    await request.post('/appointment/schedule', form)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  loadData()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除此排班？', '提示', { type: 'warning' })
  await request.delete('/appointment/schedule/' + row.id)
  ElMessage.success('删除成功')
  loadData()
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
</style>
