<template>
  <el-card>
    <template #header><span class="card-title">心理量表</span></template>
    <el-row :gutter="16">
      <el-col :span="8" v-for="item in list" :key="item.id">
        <el-card class="scale-card" shadow="hover">
          <h3>{{ item.name }}</h3>
          <p class="scale-desc">{{ item.description }}</p>
          <div class="scale-info">
            <span>{{ item.questionCount || '?' }} 题</span>
            <el-button type="primary" size="small" @click="$router.push('/student/scale/' + item.id)">开始测评</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="!list.length" description="暂无量表" />
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../utils/request'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 12

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/scale/list', { params: { page: page.value, perPage } })
  list.value = res.data.list || res.data || []
  total.value = res.data.total || list.value.length
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
.scale-card { margin-bottom: 16px; }
.scale-card h3 { font-size: 16px; margin-bottom: 8px; }
.scale-desc { font-size: 13px; color: #86909C; line-height: 1.6; margin-bottom: 12px; min-height: 42px; }
.scale-info { display: flex; justify-content: space-between; align-items: center; color: #4E5969; font-size: 13px; }
</style>
