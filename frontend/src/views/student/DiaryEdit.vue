<template>
  <el-card>
    <template #header><span class="card-title">{{ isEdit ? '编辑日记' : '发布日记' }}</span></template>
    <el-form :model="form" label-width="80px" style="max-width: 700px;">
      <el-form-item label="标题"><el-input v-model="form.title" placeholder="给日记起个标题" /></el-form-item>
      <el-form-item label="内容"><el-input v-model="form.content" type="textarea" :rows="10" placeholder="写下你今天的心情..." /></el-form-item>
      <el-form-item label="图片">
        <ImageUpload v-model="form.images" />
      </el-form-item>
      <el-form-item label="公开">
        <el-switch v-model="form.isPublic" :active-value="1" :inactive-value="0" />
        <span style="margin-left:8px;color:#86909C;font-size:13px;">公开后其他同学可在日记广场查看</span>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="saving" @click="handleSave">{{ isEdit ? '保存修改' : '发布日记' }}</el-button>
        <el-button @click="$router.back()">返回</el-button>
      </el-form-item>
    </el-form>
    <!-- 情绪分析结果 -->
    <el-card v-if="sentiment" class="sentiment-card" shadow="never">
      <h4>情感分析结果</h4>
      <el-descriptions :column="3" size="small" border>
        <el-descriptions-item label="情绪标签"><el-tag :type="emotionType(sentiment.emotionTag)">{{ sentiment.emotionTag }}</el-tag></el-descriptions-item>
        <el-descriptions-item label="评分">{{ (sentiment.score * 100).toFixed(1) }}%</el-descriptions-item>
        <el-descriptions-item label="关键词">{{ (sentiment.keywords || []).join('、') }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '../../utils/request'
import { ElMessage } from 'element-plus'
import ImageUpload from '../../components/ImageUpload.vue'

const route = useRoute()
const router = useRouter()
const isEdit = computed(() => !!route.params.id)
const saving = ref(false)
const sentiment = ref(null)
const form = reactive({ title: '', content: '', images: [], isPublic: 0 })

onMounted(async () => {
  if (route.params.id) {
    const res = await request.get('/diary/' + route.params.id)
    Object.assign(form, res.data)
    if (typeof form.images === 'string' && form.images) form.images = JSON.parse(form.images)
    if (!Array.isArray(form.images)) form.images = []
  }
})

function emotionType(tag) {
  if (tag === '积极') return 'success'
  if (tag === '消极') return 'danger'
  return 'warning'
}

async function handleSave() {
  if (!form.title || !form.content) return ElMessage.warning('请填写标题和内容')
  saving.value = true
  try {
    const payload = { ...form, images: JSON.stringify(form.images || []) }
    let res
    if (route.params.id) {
      res = await request.put('/diary/' + route.params.id, payload)
    } else {
      res = await request.post('/diary', payload)
    }
    sentiment.value = res.data?.sentiment || null
    ElMessage.success(isEdit.value ? '保存成功' : '发布成功')
    if (!isEdit.value) router.push('/student/diary')
  } catch {} finally { saving.value = false }
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
.sentiment-card { margin-top: 20px; background: #F0F9FF; border-color: #BAE6FD; }
.sentiment-card h4 { margin-bottom: 12px; color: #0369A1; }
</style>
