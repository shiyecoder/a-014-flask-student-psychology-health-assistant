<template>
  <div class="resource-center">
    <el-card class="filter-card">
      <div class="filter-bar">
        <el-input v-model="query.keyword" placeholder="搜索资源标题" clearable @keyup.enter="loadData" />
        <el-select v-model="query.type" placeholder="资源类型" clearable>
          <el-option label="文章" value="article" />
          <el-option label="视频" value="video" />
          <el-option label="音频" value="music" />
          <el-option label="技巧" value="tip" />
        </el-select>
        <el-button type="primary" @click="loadData">搜索</el-button>
      </div>
    </el-card>

    <div v-if="list.length" class="resource-grid">
      <el-card v-for="item in list" :key="item.id" class="resource-card" shadow="hover">
        <div class="resource-head">
          <el-tag effect="plain">{{ typeLabel(item.type) }}</el-tag>
          <span class="resource-date">{{ item.createdAt }}</span>
        </div>
        <div class="resource-title">{{ item.title }}</div>
        <div class="resource-category">{{ item.category || '未分类' }}</div>
        <div class="resource-content">{{ item.content || '暂无内容简介' }}</div>
        <div class="resource-actions">
          <el-button type="primary" plain @click="goDetail(item.id)">查看详情</el-button>
          <el-button v-if="item.downloadUrl" @click="download(item.downloadUrl, item.fileName || item.title)">下载附件</el-button>
        </div>
      </el-card>
    </div>
    <el-empty v-else description="暂无资源" />

    <div class="pager-wrap">
      <el-pagination
        v-model:current-page="query.page"
        :page-size="query.perPage"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadData"
      />
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import request from '../../utils/request'
import { downloadWithAuth } from '../../utils/download'

const router = useRouter()
const list = ref([])
const total = ref(0)
const query = reactive({ keyword: '', type: '', page: 1, perPage: 9 })

onMounted(() => {
  loadData()
})

async function loadData() {
  const res = await request.get('/resource/list', { params: query })
  list.value = res.data.list || []
  total.value = res.data.total || 0
}

function goDetail(id) {
  router.push('/student/resource/' + id)
}

function download(url, fileName) {
  downloadWithAuth(url, fileName)
}

function typeLabel(type) {
  return { article: '文章', video: '视频', music: '音频', tip: '技巧' }[type] || type
}
</script>

<style scoped>
.resource-center {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.filter-card {
  border-radius: 18px;
}

.filter-bar {
  display: grid;
  grid-template-columns: minmax(220px, 1fr) 180px 100px;
  gap: 12px;
}

.resource-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.resource-card {
  border-radius: 18px;
}

.resource-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.resource-date {
  font-size: 12px;
  color: #909399;
}

.resource-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 8px;
}

.resource-category {
  font-size: 13px;
  color: #059669;
  margin-bottom: 12px;
}

.resource-content {
  min-height: 66px;
  line-height: 1.7;
  color: #4b5563;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.resource-actions {
  display: flex;
  gap: 10px;
  margin-top: 16px;
}

.pager-wrap {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .filter-bar {
    grid-template-columns: 1fr;
  }
}
</style>
