<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">菜单管理</span>
        <el-button type="primary" @click="showAdd(0)"><el-icon><Plus /></el-icon>添加顶级菜单</el-button>
      </div>
    </template>
    <el-table :data="menuTree" stripe row-key="id" :tree-props="{ children: 'children' }" default-expand-all>
      <el-table-column prop="name" label="菜单名称" />
      <el-table-column prop="path" label="路由路径" />
      <el-table-column prop="icon" label="图标" />
      <el-table-column prop="sortOrder" label="排序" />
      <el-table-column label="可见">
        <template #default="{ row }"><el-tag :type="row.visible ? 'success' : 'info'" size="small">{{ row.visible ? '是' : '否' }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" min-width="180">
        <template #default="{ row }">
          <el-button v-if="!row.parentId" type="success" link size="small" @click="showAdd(row.id)">添加子菜单</el-button>
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editId ? '编辑菜单' : '添加菜单'" width="500">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="路径"><el-input v-model="form.path" placeholder="/admin/xxx" /></el-form-item>
        <el-form-item label="图标"><el-input v-model="form.icon" placeholder="Element Plus 图标名" /></el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sortOrder" :min="0" /></el-form-item>
        <el-form-item label="可见"><el-switch v-model="form.visible" :active-value="1" :inactive-value="0" /></el-form-item>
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

const menuTree = ref([])
const dialogVisible = ref(false)
const editId = ref(null)
const form = reactive({ name: '', path: '', icon: '', parentId: 0, sortOrder: 0, visible: 1 })

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/system/menu/list')
  menuTree.value = buildTree(res.data || [])
}

function buildTree(list) {
  const map = {}
  list.forEach(m => { map[m.id] = { ...m, children: [] } })
  const tree = []
  list.forEach(m => {
    if (m.parentId && map[m.parentId]) map[m.parentId].children.push(map[m.id])
    else tree.push(map[m.id])
  })
  return tree
}

function showAdd(parentId) {
  editId.value = null; Object.assign(form, { name: '', path: '', icon: '', parentId, sortOrder: 0, visible: 1 })
  dialogVisible.value = true
}

function showEdit(row) {
  editId.value = row.id; Object.assign(form, row)
  dialogVisible.value = true
}

async function handleSave() {
  if (editId.value) await request.put('/system/menu/' + editId.value, form)
  else await request.post('/system/menu', form)
  ElMessage.success('保存成功'); dialogVisible.value = false; loadData()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除菜单及其子菜单？', '提示', { type: 'warning' })
  await request.delete('/system/menu/' + row.id); ElMessage.success('删除成功'); loadData()
}
</script>

<style scoped>.card-title { font-weight: 600; font-size: 16px; }</style>
