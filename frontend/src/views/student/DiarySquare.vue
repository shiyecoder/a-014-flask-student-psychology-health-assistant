<template>
  <el-card>
    <template #header><span class="card-title">日记广场</span></template>
    <div class="diary-grid">
      <el-card v-for="item in list" :key="item.id" class="diary-card" shadow="hover">
        <div class="diary-header">
          <el-avatar :size="32" :src="item.authorAvatar || ''">{{ (item.authorName || '匿').charAt(0) }}</el-avatar>
          <div>
            <div class="diary-author">{{ item.authorName }}</div>
            <div class="diary-time">{{ $formatTime(item.createdAt, 'MM-DD HH:mm') }}</div>
          </div>
          <el-tag v-if="item.emotionTag" :type="emotionType(item.emotionTag)" size="small" class="diary-tag">{{ item.emotionTag }}</el-tag>
        </div>
        <h4 class="diary-title">{{ item.title }}</h4>
        <p class="diary-content">{{ item.content }}</p>
        <!-- 图片 -->
        <div v-if="item.parsedImages && item.parsedImages.length" class="diary-images">
          <el-image v-for="(img, i) in item.parsedImages.slice(0, 3)" :key="i" :src="img" fit="cover" :preview-src-list="item.parsedImages" class="diary-img" />
        </div>
        <div class="diary-actions">
          <el-button :type="item.isLiked ? 'primary' : ''" link size="small" @click="toggleLike(item)">
            <el-icon><component :is="item.isLiked ? 'StarFilled' : 'Star'" /></el-icon> {{ item.likeCount || 0 }}
          </el-button>
          <el-button link size="small" @click="showComments(item)"><el-icon><ChatDotRound /></el-icon> {{ item.commentCount || 0 }}</el-button>
        </div>
      </el-card>
    </div>
    <div v-if="!list.length" style="text-align:center;padding:40px;">
      <el-empty description="暂无公开日记" />
    </div>
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 评论弹窗 -->
    <el-dialog v-model="commentDialogVisible" title="评论" width="500">
      <div class="comment-list" v-if="comments.length">
        <div v-for="c in comments" :key="c.id" class="comment-item">
          <el-avatar :size="28" :src="c.authorAvatar || ''">{{ (c.authorName || '').charAt(0) }}</el-avatar>
          <div class="comment-body">
            <span class="comment-name">{{ c.authorName }}</span>
            <p>{{ c.content }}</p>
            <span class="comment-time">{{ $formatTime(c.createdAt) }}</span>
          </div>
        </div>
      </div>
      <el-empty v-else description="暂无评论" :image-size="60" />
      <div style="display:flex;gap:8px;margin-top:12px;">
        <el-input v-model="newComment" placeholder="写下你的评论..." @keyup.enter="submitComment" />
        <el-button type="primary" @click="submitComment">发送</el-button>
      </div>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessage } from 'element-plus'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 12
const commentDialogVisible = ref(false)
const comments = ref([])
const newComment = ref('')
const currentDiary = ref(null)

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/diary/square', { params: { page: page.value, perPage } })
  list.value = (res.data.list || []).map(d => ({
    ...d,
    parsedImages: parseImages(d.images)
  }))
  total.value = res.data.total
}

function parseImages(images) {
  if (!images) return []
  if (Array.isArray(images)) return images
  try { return JSON.parse(images) } catch { return [] }
}

function emotionType(tag) {
  if (tag === '积极') return 'success'
  if (tag === '消极') return 'danger'
  return 'warning'
}

async function toggleLike(item) {
  if (item.isLiked) {
    await request.delete('/diary/' + item.id + '/like')
    item.isLiked = false
    item.likeCount--
  } else {
    await request.post('/diary/' + item.id + '/like')
    item.isLiked = true
    item.likeCount++
  }
}

async function showComments(item) {
  currentDiary.value = item
  commentDialogVisible.value = true
  const res = await request.get('/diary/' + item.id + '/comments')
  comments.value = res.data || []
}

async function submitComment() {
  if (!newComment.value.trim()) return
  await request.post('/diary/' + currentDiary.value.id + '/comment', { content: newComment.value })
  ElMessage.success('评论成功')
  newComment.value = ''
  currentDiary.value.commentCount++
  const res = await request.get('/diary/' + currentDiary.value.id + '/comments')
  comments.value = res.data || []
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
.diary-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
.diary-card :deep(.el-card__body) { padding: 16px; }
.diary-header { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.diary-author { font-size: 14px; font-weight: 500; }
.diary-time { font-size: 12px; color: #86909C; }
.diary-tag { margin-left: auto; }
.diary-title { font-size: 15px; margin-bottom: 6px; }
.diary-content { font-size: 13px; color: #4E5969; line-height: 1.6; max-height: 60px; overflow: hidden; text-overflow: ellipsis; }
.diary-images { display: flex; gap: 6px; margin-top: 10px; }
.diary-img { width: 80px; height: 80px; border-radius: 6px; }
.diary-actions { display: flex; gap: 16px; margin-top: 10px; padding-top: 10px; border-top: 1px solid #F2F3F5; }
.comment-list { max-height: 300px; overflow-y: auto; }
.comment-item { display: flex; gap: 10px; padding: 10px 0; border-bottom: 1px solid #F2F3F5; }
.comment-name { font-weight: 500; font-size: 13px; }
.comment-body p { margin: 4px 0; font-size: 14px; }
.comment-time { font-size: 12px; color: #86909C; }
</style>
