<template>
  <el-card>
    <template #header>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="card-title">{{ scale.name }}</span>
        <span v-if="!submitted" style="color:#86909C;font-size:13px;">{{ currentIdx + 1 }} / {{ questions.length }}</span>
      </div>
    </template>
    <p v-if="scale.description && !submitted" style="color:#86909C;margin-bottom:12px;">{{ scale.description }}</p>
    <div v-if="!submitted && questions.length">
      <!-- 进度条 -->
      <el-progress :percentage="progressPct" :stroke-width="10" style="margin-bottom:24px;" />
      <!-- 当前题目 -->
      <div class="question-item">
        <div class="question-title">{{ currentIdx + 1 }}. {{ currentQ.content }}</div>
        <el-radio-group v-model="answers[currentQ.id]" class="option-group">
          <el-radio
            v-for="opt in parseOptions(currentQ.options)"
            :key="opt.value"
            :value="opt.value"
            class="option-radio"
          >
            <span class="option-label">{{ opt.label }}</span>
          </el-radio>
        </el-radio-group>
      </div>
      <!-- 导航按钮 -->
      <div style="margin-top:32px;display:flex;justify-content:space-between;">
        <el-button :disabled="currentIdx === 0" @click="currentIdx--">上一题</el-button>
        <div>
          <el-button v-if="currentIdx < questions.length - 1" type="primary" @click="goNext">下一题</el-button>
          <el-button v-else type="primary" :loading="submitting" @click="confirmSubmit">提交测评</el-button>
        </div>
      </div>
    </div>
    <!-- 结果展示 -->
    <div v-else-if="submitted" class="result-section">
      <el-result icon="success" title="测评完成">
        <template #sub-title>
          <p>总分：{{ result.totalScore }}</p>
          <p>评估等级：<el-tag :type="levelType(result.level)">{{ result.level }}</el-tag></p>
        </template>
        <template #extra>
          <el-button type="primary" @click="$router.push('/student/assessment/' + result.id)">查看报告</el-button>
          <el-button @click="$router.push('/student/scale')">返回列表</el-button>
        </template>
      </el-result>
    </div>
  </el-card>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '../../utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const scale = ref({})
const questions = ref([])
const answers = reactive({})
const submitted = ref(false)
const submitting = ref(false)
const result = ref({})
const currentIdx = ref(0)

const currentQ = computed(() => questions.value[currentIdx.value] || {})
const answeredCount = computed(() => questions.value.filter(q => answers[q.id] !== undefined).length)
const progressPct = computed(() => questions.value.length ? Math.round(answeredCount.value / questions.value.length * 100) : 0)

onMounted(async () => {
  const res = await request.get('/scale/' + route.params.id)
  scale.value = res.data.scale || res.data
  questions.value = res.data.questions || []
})

function parseOptions(opts) {
  if (!opts) return []
  if (typeof opts === 'string') {
    try { return JSON.parse(opts) } catch { return [] }
  }
  return opts
}

function levelType(level) {
  if (level === '正常') return 'success'
  if (level === '轻度' || level === '轻度抑郁') return 'warning'
  return 'danger'
}

function goNext() {
  if (answers[currentQ.value.id] === undefined) return ElMessage.warning('请先作答当前题目')
  currentIdx.value++
}

async function confirmSubmit() {
  const unanswered = questions.value.filter(q => answers[q.id] === undefined)
  if (unanswered.length) return ElMessage.warning('还有' + unanswered.length + '题未作答，请返回补充')
  try {
    await ElMessageBox.confirm(
      `您已完成全部 ${questions.value.length} 题，确认提交测评吗？提交后不可修改。`,
      '提交确认', { confirmButtonText: '确认提交', cancelButtonText: '再检查一下', type: 'info' }
    )
    handleSubmit()
  } catch {}
}

async function handleSubmit() {
  submitting.value = true
  try {
    const res = await request.post('/scale/' + route.params.id + '/submit', {
      answers: Object.entries(answers).map(([qid, val]) => ({ questionId: Number(qid), answer: val }))
    })
    result.value = res.data
    submitted.value = true
    ElMessage.success('测评提交成功')
  } catch {} finally { submitting.value = false }
}
</script>

<style scoped>
.card-title { font-weight: 600; font-size: 16px; }
.question-item { margin-bottom: 24px; }
.question-title { font-size: 15px; font-weight: 500; margin-bottom: 18px; line-height: 1.8; }
.option-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
  width: 100%;
}

:deep(.option-radio) {
  margin-right: 0;
  width: 100%;
  min-height: 52px;
  border: 1px solid #e5e7eb;
  border-radius: 14px;
  background: #ffffff;
  padding: 14px 16px;
  transition: all 0.2s ease;
  box-sizing: border-box;
}

:deep(.option-radio:hover) {
  border-color: #94b8ff;
  background: #f8fbff;
}

:deep(.option-radio.is-checked) {
  border-color: #3b82f6;
  background: #eff6ff;
}

:deep(.option-radio .el-radio__label) {
  display: block;
  width: 100%;
  padding-left: 10px;
  white-space: normal;
  color: #1f2937;
  line-height: 1.8;
}

:deep(.option-radio .el-radio__input) {
  align-self: flex-start;
  margin-top: 5px;
}

.option-label {
  display: block;
}
.result-section { text-align: center; padding: 20px; }
</style>
