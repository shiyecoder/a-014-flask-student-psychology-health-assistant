<template>
  <el-card>
    <template #header><span class="card-title">心理咨询师</span></template>
    <el-row :gutter="16">
      <el-col :span="8" v-for="item in list" :key="item.id">
        <el-card class="counselor-card" shadow="hover">
          <div class="counselor-info">
            <el-avatar :size="56" :src="item.avatar">{{ (item.realName || '咨').charAt(0) }}</el-avatar>
            <div>
              <h3>{{ item.realName }}</h3>
              <span class="counselor-title">{{ item.title || '心理咨询师' }}</span>
            </div>
          </div>
          <div v-if="item.avgRating" class="counselor-rating">
            <el-rate :model-value="item.avgRating" disabled show-score text-color="#F59E0B" score-template="{value}" />
            <span class="rating-count">({{ item.ratingCount }}次评价)</span>
          </div>
          <p v-if="item.specialty" class="counselor-spec">擅长：{{ item.specialty }}</p>
          <p v-if="item.bio" class="counselor-bio">{{ item.bio }}</p>
          <el-button type="primary" style="width:100%;margin-top:12px;" @click="showSchedule(item)">查看排班预约</el-button>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="!list.length" description="暂无咨询师" />
    <div style="margin-top:16px;display:flex;justify-content:flex-end;">
      <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="loadData" />
    </div>

    <!-- 排班预约弹窗 -->
    <el-dialog v-model="scheduleVisible" :title="selectedCounselor?.realName + ' 的排班'" width="600">
      <el-table :data="schedules" stripe>
        <el-table-column label="星期">
          <template #default="{ row }">{{ weekdays[row.weekday] }}</template>
        </el-table-column>
        <el-table-column prop="startTime" label="开始时间" />
        <el-table-column prop="endTime" label="结束时间" />
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="bookAppointment(row)">预约</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 预约表单 -->
    <el-dialog v-model="bookVisible" title="预约咨询" width="500">
      <el-form :model="bookForm" label-width="80px">
        <el-form-item label="预约日期"><el-date-picker v-model="bookForm.date" type="date" placeholder="选择日期" style="width:100%;" /></el-form-item>
        <el-form-item label="时间段"><el-input :value="bookForm.timeSlot" disabled /></el-form-item>
        <el-form-item label="预约原因"><el-input v-model="bookForm.reason" type="textarea" :rows="3" placeholder="请简要描述您的咨询需求" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="bookVisible = false">取消</el-button>
        <el-button type="primary" :loading="booking" @click="submitBook">确认预约</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessage } from 'element-plus'
import { formatTime } from '../../utils/date'

const list = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 9
const scheduleVisible = ref(false)
const schedules = ref([])
const selectedCounselor = ref(null)
const bookVisible = ref(false)
const booking = ref(false)
const bookForm = reactive({ date: '', timeSlot: '', scheduleId: null, counselorId: null, reason: '' })
const weekdays = { 1: '周一', 2: '周二', 3: '周三', 4: '周四', 5: '周五', 6: '周六', 7: '周日' }

onMounted(() => loadData())

async function loadData() {
  const res = await request.get('/appointment/counselors', { params: { page: page.value, perPage } })
  list.value = res.data.list || res.data || []
  total.value = res.data.total || list.value.length
}

async function showSchedule(c) {
  selectedCounselor.value = c
  const res = await request.get('/appointment/schedule/' + c.id)
  schedules.value = res.data || []
  scheduleVisible.value = true
}

function bookAppointment(schedule) {
  bookForm.counselorId = selectedCounselor.value.id
  bookForm.scheduleId = schedule.id
  bookForm.timeSlot = schedule.startTime + ' - ' + schedule.endTime
  bookForm.date = ''
  bookForm.reason = ''
  bookVisible.value = true
}

async function submitBook() {
  if (!bookForm.date) return ElMessage.warning('请选择预约日期')
  booking.value = true
  try {
    await request.post('/appointment', {
      counselorId: bookForm.counselorId,
      scheduleId: bookForm.scheduleId,
      appointmentDate: formatTime(bookForm.date, 'YYYY-MM-DD'),
      timeSlot: bookForm.timeSlot,
      reason: bookForm.reason
    })
    ElMessage.success('预约成功，请等待咨询师确认')
    bookVisible.value = false
    scheduleVisible.value = false
  } catch {} finally { booking.value = false }
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
.counselor-card { margin-bottom: 16px; }
.counselor-info { display: flex; align-items: center; gap: 14px; margin-bottom: 10px; }
.counselor-info h3 { font-size: 16px; margin-bottom: 2px; }
.counselor-title { font-size: 13px; color: #86909C; }
.counselor-spec { font-size: 13px; color: #2563EB; margin-bottom: 4px; }
.counselor-bio { font-size: 13px; color: #4E5969; line-height: 1.5; max-height: 42px; overflow: hidden; }
.counselor-rating { display: flex; align-items: center; gap: 6px; margin-bottom: 6px; }
.rating-count { font-size: 12px; color: #86909C; }
</style>
