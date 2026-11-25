<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">资源管理</span>
        <el-button type="primary" @click="showAdd"><el-icon><Plus /></el-icon>添加资源</el-button>
      </div>
    </template>
    <el-form inline>
      <el-form-item><el-input v-model="query.keyword" placeholder="搜索标题" clearable @keyup.enter="loadData" /></el-form-item>
      <el-form-item>
        <el-select v-model="query.type" placeholder="类型" clearable style="width: 150px;">
          <el-option label="文章" value="article" />
          <el-option label="视频" value="video" />
          <el-option label="音频" value="music" />
          <el-option label="技巧" value="tip" />
        </el-select>
      </el-form-item>
      <el-form-item><el-button type="primary" @click="loadData">搜索</el-button></el-form-item>
    </el-form>
    <el-table :data="list" stripe>
      <el-table-column prop="title" label="标题" show-overflow-tooltip />
      <el-table-column prop="type" label="类型" width="100">
        <template #default="{ row }"><el-tag size="small">{{ typeMap[row.type] || row.type }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="category" label="分类" show-overflow-tooltip />
      <el-table-column label="附件" min-width="120">
        <template #default="{ row }">
          <el-button v-if="row.downloadUrl" type="primary" link @click="handleDownload(row)">{{ row.fileName || '下载文件' }}</el-button>
          <span v-else style="color:#999">无</span>
        </template>
      </el-table-column>
      <el-table-column label="标签" show-overflow-tooltip>
        <template #default="{ row }">{{ row.tags }}</template>
      </el-table-column>
      <el-table-column label="创建时间">
        <template #default="{ row }">{{ $formatTime(row.createdAt) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="120">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="query.page" :page-size="query.perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <el-dialog v-model="dialogVisible" :title="editId ? '编辑资源' : '添加资源'" width="600">
      <el-form :model="form" label-width="80px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.type" style="width: 100%;">
            <el-option label="文章" value="article" /><el-option label="视频" value="video" />
            <el-option label="音频" value="music" /><el-option label="技巧" value="tip" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" placeholder="如：治愈、成长、心理科普" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="form.content" type="textarea" :rows="5" /></el-form-item>
        <el-form-item label="资源文件">
          <el-upload
            :action="uploadUrl"
            :headers="uploadHeaders"
            :on-success="handleFileSuccess"
            :on-remove="handleFileRemove"
            :file-list="fileList"
            :limit="1"
            :on-exceed="() => ElMessage.warning('只能上传一个文件')"
            accept=".pdf,.doc,.docx,.ppt,.pptx,.xls,.xlsx,.mp3,.mp4,.avi,.mov,.zip,.rar,.txt,.png,.jpg,.jpeg,.gif,.webp"
          >
            <el-button type="primary" plain><el-icon><Upload /></el-icon>点击上传</el-button>
            <template #tip>
              <div class="el-upload__tip">支持 PDF、Word、PPT、音视频等文件，最大16MB</div>
            </template>
          </el-upload>
          <div v-if="form.fileUrl && !fileList.length" style="margin-top: 4px;">
            <el-link type="primary" :href="form.fileUrl" target="_blank">{{ form.fileName || '已上传文件' }}</el-link>
            <el-button type="danger" link size="small" style="margin-left: 8px;" @click="handleFileRemove">删除</el-button>
          </div>
        </el-form-item>
        <el-form-item label="标签"><el-input v-model="form.tags" placeholder="逗号分隔" /></el-form-item>
        <el-form-item label="封面">
          <ImageUpload v-model="form.coverImage" :single="true" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'
import ImageUpload from '../../components/ImageUpload.vue'
import { downloadWithAuth } from '../../utils/download'

const list = ref([])
const total = ref(0)
const query = reactive({ keyword: '', type: '', page: 1, perPage: 10 })
const dialogVisible = ref(false)
const editId = ref(null)
const form = reactive({ title: '', category: '', type: 'article', content: '', fileUrl: '', fileName: '', tags: '', coverImage: '' })
const fileList = ref([])
const typeMap = { article: '文章', video: '视频', music: '音频', tip: '技巧' }

const uploadUrl = '/api/upload/resource'
const uploadHeaders = computed(() => {
  const token = localStorage.getItem('mh_token')
  return token ? { Authorization: 'Bearer ' + token } : {}
})

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/resource/list', { params: query })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

function showAdd() {
  editId.value = null
  Object.assign(form, { title: '', category: '', type: 'article', content: '', fileUrl: '', fileName: '', tags: '', coverImage: '' })
  fileList.value = []
  dialogVisible.value = true
}
function showEdit(row) {
  editId.value = row.id
  Object.assign(form, {
    title: row.title,
    category: row.category || '',
    type: row.type || 'article',
    content: row.content,
    fileUrl: row.fileUrl || '',
    fileName: row.fileName || '',
    tags: row.tags,
    coverImage: row.coverImage
  })
  fileList.value = row.fileUrl ? [buildFileItem(row.fileName || '已上传文件', row.fileUrl)] : []
  dialogVisible.value = true
}

function buildFileItem(name, url) {
  return {
    name,
    url,
    status: 'success',
    uid: url || name
  }
}

function handleFileSuccess(res) {
  if (res.code === 200) {
    form.fileUrl = res.data.url
    form.fileName = res.data.fileName
    fileList.value = [buildFileItem(res.data.fileName, res.data.url)]
    ElMessage.success('文件上传成功')
  } else {
    ElMessage.error(res.msg || '上传失败')
  }
}
function handleFileRemove() {
  form.fileUrl = ''
  form.fileName = ''
  fileList.value = []
}

async function handleSave() {
  const payload = { ...form }
  if (editId.value) await request.put('/resource/' + editId.value, payload)
  else await request.post('/resource', payload)
  ElMessage.success('保存成功'); dialogVisible.value = false; loadData()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除？', '提示', { type: 'warning' })
  await request.delete('/resource/' + row.id); ElMessage.success('删除成功'); loadData()
}

function handleDownload(row) {
  downloadWithAuth(row.downloadUrl, row.fileName || row.title || 'resource')
}
</script>

<style scoped>.card-title { font-weight: 600; font-size: 16px; }</style>
