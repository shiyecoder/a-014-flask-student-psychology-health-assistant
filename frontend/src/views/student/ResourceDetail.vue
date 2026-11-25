<template>
  <div class="resource-detail-page">
    <el-card v-loading="loading" class="detail-card">
      <template #header>
        <div class="detail-header">
          <div>
            <div class="detail-title">{{ detail.title || '资源详情' }}</div>
            <div class="detail-meta">
              <el-tag effect="plain">{{ typeLabel(detail.type) }}</el-tag>
              <span>{{ detail.category || '未分类' }}</span>
              <span>{{ detail.createdAt }}</span>
            </div>
          </div>
          <div class="detail-actions">
            <el-button @click="router.push('/student/resource')">返回列表</el-button>
            <el-button v-if="detail.downloadUrl" type="primary" @click="download(detail.downloadUrl)">下载附件</el-button>
          </div>
        </div>
      </template>

      <div class="detail-content">{{ detail.content || '暂无详细内容。' }}</div>

      <div v-if="detail.fileName" class="file-panel">
        <div class="file-title">资源附件</div>
        <div class="file-row">
          <span>{{ detail.fileName }}</span>
          <el-button type="primary" link @click="download(detail.downloadUrl)">下载文件</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '../../utils/request'
import { downloadWithAuth } from '../../utils/download'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const detail = ref({})

onMounted(() => {
  loadDetail()
})

async function loadDetail() {
  loading.value = true
  try {
    const res = await request.get('/resource/' + route.params.id)
    detail.value = res.data || {}
  } finally {
    loading.value = false
  }
}

function download(url) {
  downloadWithAuth(url, detail.value.fileName || detail.value.title || 'resource')
}

function typeLabel(type) {
  return { article: '文章', video: '视频', music: '音频', tip: '技巧' }[type] || type
}
</script>

<style scoped>
.resource-detail-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.detail-card {
  border-radius: 20px;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.detail-title {
  font-size: 24px;
  font-weight: 700;
  color: #111827;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 10px;
  color: #6b7280;
  font-size: 13px;
}

.detail-actions {
  display: flex;
  gap: 10px;
}

.detail-content {
  padding: 8px 2px 0;
  line-height: 1.9;
  font-size: 15px;
  color: #374151;
  white-space: pre-wrap;
}

.file-panel {
  margin-top: 24px;
  padding: 18px;
  border-radius: 16px;
  background: #f8fafc;
}

.file-title {
  font-size: 15px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 12px;
}

.file-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  color: #4b5563;
}

@media (max-width: 768px) {
  .detail-header {
    flex-direction: column;
  }

  .detail-actions,
  .file-row {
    width: 100%;
  }
}
</style>
