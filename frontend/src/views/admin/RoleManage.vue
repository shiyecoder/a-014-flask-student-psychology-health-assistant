<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">角色管理</span>
        <el-button type="primary" @click="showAdd"><el-icon><Plus /></el-icon>添加角色</el-button>
      </div>
    </template>
    <el-table :data="list" stripe>
      <el-table-column prop="name" label="角色名称" />
      <el-table-column prop="code" label="角色编码" />
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column label="操作" min-width="160">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button type="success" link size="small" @click="showMenuAssign(row)">分配菜单</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="editId ? '编辑角色' : '添加角色'" width="500">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="编码"><el-input v-model="form.code" :disabled="!!editId" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- 菜单分配弹窗（隐藏菜单管理项） -->
    <el-dialog v-model="menuAssignVisible" :title="'为 ' + currentRole?.name + ' 分配菜单'" width="500">
      <el-tree
        ref="menuTreeRef"
        :data="menuTree"
        show-checkbox
        node-key="id"
        :default-checked-keys="currentMenuIds"
        :props="{ label: 'name', children: 'children' }"
      />
      <template #footer>
        <el-button @click="menuAssignVisible = false">取消</el-button>
        <el-button type="primary" @click="saveMenuAssign">保存</el-button>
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
const form = reactive({ name: '', code: '', description: '' })
const menuAssignVisible = ref(false)
const currentRole = ref(null)
const currentMenuIds = ref([])
const menuTree = ref([])
const menuTreeRef = ref()

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/system/role/list')
  list.value = res.data || []
}

function showAdd() { editId.value = null; Object.assign(form, { name: '', code: '', description: '' }); dialogVisible.value = true }
function showEdit(row) { editId.value = row.id; Object.assign(form, row); dialogVisible.value = true }

async function handleSave() {
  if (editId.value) await request.put('/system/role/' + editId.value, form)
  else await request.post('/system/role', form)
  ElMessage.success('保存成功'); dialogVisible.value = false; loadData()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除？', '提示'); await request.delete('/system/role/' + row.id); ElMessage.success('删除成功'); loadData()
}

async function showMenuAssign(row) {
  currentRole.value = row
  // 按角色过滤菜单，避免在分配时看到其他角色菜单
  const menuRes = await request.get('/system/menu/list')
  const allMenus = (menuRes.data || []).filter(m => m.visible !== 0)
  const filteredMenus = filterMenusByRole(allMenus, row.code)
  menuTree.value = buildTree(filteredMenus)
  // 加载角色已有菜单
  const roleMenuRes = await request.get('/system/role/' + row.id + '/menus')
  const allowedMenuIds = new Set(filteredMenus.map(m => m.id))
  currentMenuIds.value = (roleMenuRes.data || []).filter(id => allowedMenuIds.has(id))
  menuAssignVisible.value = true
}

function filterMenusByRole(list, roleCode) {
  const prefixMap = {
    admin: '/admin/',
    counselor: '/counselor/',
    student: '/student/'
  }
  const prefix = prefixMap[roleCode]
  if (!prefix) return list

  const menuMap = new Map(list.map(menu => [menu.id, { ...menu }]))
  const keepIds = new Set()

  list.forEach(menu => {
    if (menu.path && menu.path.startsWith(prefix)) {
      let current = menu
      while (current) {
        keepIds.add(current.id)
        current = current.parentId ? menuMap.get(current.parentId) : null
      }
    }
  })

  return list.filter(menu => keepIds.has(menu.id))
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

async function saveMenuAssign() {
  const checked = menuTreeRef.value.getCheckedKeys()
  const half = menuTreeRef.value.getHalfCheckedKeys()
  const menuIds = [...checked, ...half]
  await request.put('/system/role/' + currentRole.value.id + '/menus', { menuIds })
  ElMessage.success('保存成功')
  menuAssignVisible.value = false
}
</script>

<style scoped>.card-title { font-weight: 600; font-size: 16px; }</style>
