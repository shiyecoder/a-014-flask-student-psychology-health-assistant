<template>
  <div class="register-page" :style="pageStyle">
    <!-- 动画背景 -->
    <div class="bg-layer">
      <div class="bg-circle c1"></div>
      <div class="bg-circle c2"></div>
      <div class="bg-circle c3"></div>
      <div class="wave-bottom">
        <svg viewBox="0 0 1440 320" preserveAspectRatio="none">
          <path fill="rgba(255,255,255,0.06)" d="M0,160L60,170.7C120,181,240,203,360,208C480,213,600,203,720,176C840,149,960,107,1080,106.7C1200,107,1320,149,1380,170.7L1440,192L1440,320L0,320Z"/>
        </svg>
      </div>
    </div>

    <div class="register-card" :class="{ 'card-enter': mounted }">
      <!-- 左侧 -->
      <div class="card-left">
        <div class="brand-content">
          <div class="logo-icon">
            <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
              <circle cx="24" cy="24" r="22" stroke="rgba(255,255,255,0.3)" stroke-width="2"/>
              <path d="M16 20a8 8 0 1116 0c0 5-8 12-8 12S16 25 16 20z" fill="rgba(255,255,255,0.9)"/>
              <circle cx="24" cy="19" r="2.5" fill="#2563EB"/>
            </svg>
          </div>
          <h1 class="brand-title">加入我们</h1>
          <p class="brand-subtitle">注册成为心理健康助手用户<br/>开启您的心灵成长之旅</p>
          <div class="divider"></div>
          <div class="steps">
            <div class="step" :class="{ active: stepNum >= 1 }"><div class="step-dot">1</div><span>填写基本信息</span></div>
            <div class="step-line" :class="{ active: stepNum >= 2 }"></div>
            <div class="step" :class="{ active: stepNum >= 2 }"><div class="step-dot">2</div><span>完善个人资料</span></div>
            <div class="step-line" :class="{ active: stepNum >= 3 }"></div>
            <div class="step" :class="{ active: stepNum >= 3 }"><div class="step-dot">3</div><span>提交注册</span></div>
          </div>
        </div>
        <div class="deco-ring r1"></div>
        <div class="deco-ring r2"></div>
      </div>

      <!-- 右侧表单 -->
      <div class="card-right">
        <div class="form-area">
          <h2 class="form-title">用户注册</h2>
          <p class="form-desc">请填写以下信息完成注册</p>
          <el-form ref="formRef" :model="form" :rules="rules" label-width="0" size="large" class="reg-form">
            <el-form-item prop="role">
              <el-select v-model="form.role" placeholder="选择注册角色" style="width: 100%" @change="onRoleChange">
                <el-option label="学生" value="student">
                  <div style="display:flex;align-items:center;gap:8px"><el-icon><User /></el-icon>学生</div>
                </el-option>
                <el-option label="咨询师" value="counselor">
                  <div style="display:flex;align-items:center;gap:8px"><el-icon><Service /></el-icon>咨询师</div>
                </el-option>
              </el-select>
            </el-form-item>
            <el-form-item prop="username"><el-input v-model="form.username" placeholder="用户名" prefix-icon="User" @input="calcStep" /></el-form-item>
            <el-form-item prop="password"><el-input v-model="form.password" type="password" placeholder="密码（不少于6位）" prefix-icon="Lock" show-password @input="calcStep" /></el-form-item>
            <el-form-item prop="realName"><el-input v-model="form.realName" placeholder="真实姓名" prefix-icon="UserFilled" @input="calcStep" /></el-form-item>
            <el-form-item prop="phone"><el-input v-model="form.phone" placeholder="手机号" prefix-icon="Phone" @input="calcStep" /></el-form-item>
            <!-- 学生额外字段 -->
            <transition name="slide-down">
              <div v-if="form.role === 'student'" class="extra-fields">
                <el-form-item><el-input v-model="form.studentNo" placeholder="学号" @input="calcStep" /></el-form-item>
                <el-form-item>
                  <el-select v-model="form.college" placeholder="选择学院" style="width: 100%" @change="calcStep">
                    <el-option v-for="c in colleges" :key="c" :label="c" :value="c" />
                  </el-select>
                </el-form-item>
                <el-form-item><el-input v-model="form.className" placeholder="班级" @input="calcStep" /></el-form-item>
              </div>
            </transition>
            <el-form-item>
              <el-button type="primary" :loading="loading" class="reg-btn" @click="handleRegister">
                <span v-if="!loading">注 册</span>
                <span v-else>注册中...</span>
              </el-button>
            </el-form-item>
          </el-form>
          <div class="form-footer">
            <span>已有账号？</span>
            <router-link to="/login" class="link">← 返回登录</router-link>
          </div>
        </div>
      </div>
    </div>

    <div class="copyright">© 2026 大学生心理健康助手系统</div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import authBgUrl from '../assets/auth-mental-bg.svg'

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const mounted = ref(false)
const stepNum = ref(1)
const pageStyle = {
  backgroundImage: `linear-gradient(135deg, rgba(7,20,36,0.78), rgba(19,46,74,0.56)), url(${authBgUrl})`
}
const colleges = ['计算机科学与技术学院', '土木工程学院', '建筑学院', '管理工程学院', '艺术学院', '外国语学院', '理学院']
const form = reactive({ role: 'student', username: '', password: '', realName: '', phone: '', studentNo: '', college: '', className: '' })
const rules = {
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }, { min: 6, message: '密码不少于6位', trigger: 'blur' }],
  realName: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }]
}

onMounted(() => { setTimeout(() => { mounted.value = true }, 50) })

function onRoleChange() { calcStep() }
function calcStep() {
  if (form.username && form.password) {
    if (form.realName || form.phone) { stepNum.value = 2 }
    else { stepNum.value = 1 }
    if (form.role === 'student' && form.studentNo && form.college) { stepNum.value = 3 }
    else if (form.role === 'counselor' && form.realName && form.phone) { stepNum.value = 3 }
  } else { stepNum.value = 1 }
}

async function handleRegister() {
  await formRef.value?.validate()
  loading.value = true
  try {
    await request.post('/auth/register', form)
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch {} finally { loading.value = false }
}
</script>

<style scoped>
/* ===== 背景 ===== */
.register-page {
  min-height: 100vh; display: flex; align-items: center; justify-content: center; position: relative; overflow: hidden;
  background-color: #10253D;
  background-position: center;
  background-size: cover;
  background-repeat: no-repeat;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}
.register-page::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(255,255,255,0.06), transparent 28%, rgba(8,16,28,0.24));
  pointer-events: none;
}
.bg-layer { position: absolute; inset: 0; pointer-events: none; }
.bg-circle { position: absolute; border-radius: 50%; opacity: 0.08; background: radial-gradient(circle, #60A5FA, transparent); }
.c1 { width: 500px; height: 500px; top: -150px; left: -100px; animation: float1 22s ease-in-out infinite; }
.c2 { width: 350px; height: 350px; bottom: -80px; right: -60px; animation: float2 27s ease-in-out infinite; }
.c3 { width: 250px; height: 250px; top: 50%; right: 25%; animation: float3 19s ease-in-out infinite; }
@keyframes float1 { 0%,100% { transform: translate(0,0); } 50% { transform: translate(30px, 40px); } }
@keyframes float2 { 0%,100% { transform: translate(0,0); } 50% { transform: translate(-35px, -30px); } }
@keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(-20px, 25px) scale(1.05); } }
.wave-bottom { position: absolute; bottom: 0; left: 0; width: 100%; line-height: 0; }
.wave-bottom svg { width: 100%; height: 120px; }

/* ===== 卡片 ===== */
.register-card {
  display: flex; width: 1000px; min-height: 640px; border-radius: 20px; overflow: hidden; position: relative; z-index: 1;
  background: rgba(247,250,252,0.92); backdrop-filter: blur(22px);
  box-shadow: 0 30px 90px rgba(1, 10, 20, 0.46), 0 0 0 1px rgba(255,255,255,0.14);
  opacity: 0; transform: translateY(30px) scale(0.97);
  transition: all 0.7s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.card-enter { opacity: 1; transform: translateY(0) scale(1); }

/* ===== 左侧 ===== */
.card-left {
  width: 380px; flex-shrink: 0; position: relative; overflow: hidden; padding: 50px 36px;
  background: linear-gradient(180deg, rgba(10,27,45,0.9), rgba(18,52,86,0.78));
  display: flex; align-items: center;
}
.brand-content { position: relative; z-index: 2; color: #fff; }
.logo-icon { margin-bottom: 20px; }
.brand-title { font-size: 28px; font-weight: 700; margin-bottom: 10px; }
.brand-subtitle { font-size: 14px; opacity: 0.82; line-height: 1.9; }
.divider { width: 52px; height: 3px; background: linear-gradient(90deg, #AEE1FF, rgba(255,255,255,0.25)); border-radius: 2px; margin: 28px 0; }
.steps { display: flex; flex-direction: column; gap: 0; }
.step { display: flex; align-items: center; gap: 14px; font-size: 14px; opacity: 0.5; transition: opacity 0.4s; }
.step.active { opacity: 1; }
.step-dot {
  width: 30px; height: 30px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.4);
  display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 600;
  transition: all 0.4s;
}
.step.active .step-dot { background: rgba(255,255,255,0.2); border-color: #fff; }
.step-line { width: 2px; height: 24px; margin-left: 14px; background: rgba(255,255,255,0.2); transition: background 0.4s; }
.step-line.active { background: rgba(255,255,255,0.5); }
.deco-ring { position: absolute; border: 2px solid rgba(255,255,255,0.08); border-radius: 50%; }
.r1 { width: 260px; height: 260px; bottom: -70px; right: -70px; animation: spin1 30s linear infinite; }
.r2 { width: 160px; height: 160px; top: -30px; right: 20px; animation: spin1 22s linear infinite reverse; }
@keyframes spin1 { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

/* ===== 右侧 ===== */
.card-right {
  flex: 1; display: flex; align-items: flex-start; justify-content: center; padding: 44px 48px; overflow-y: auto;
  background: linear-gradient(180deg, rgba(255,255,255,0.95), rgba(243,247,251,0.96));
}
.form-area { width: 100%; max-width: 400px; }
.form-title { font-size: 28px; font-weight: 700; color: #10253D; margin-bottom: 6px; }
.form-desc { font-size: 14px; color: #6B7A8C; margin-bottom: 28px; }
.reg-form :deep(.el-input__wrapper),
.reg-form :deep(.el-select .el-input__wrapper) {
  border-radius: 10px; padding: 4px 12px;
  box-shadow: 0 0 0 1px #E5E7EB; transition: box-shadow 0.3s;
}
.reg-form :deep(.el-input__wrapper):hover,
.reg-form :deep(.el-select .el-input__wrapper):hover { box-shadow: 0 0 0 1px #93C5FD; }
.reg-form :deep(.el-input__wrapper.is-focus),
.reg-form :deep(.el-select .el-input__wrapper.is-focus) { box-shadow: 0 0 0 2px #2563EB, 0 0 16px rgba(37,99,235,0.1); }

.extra-fields { /* 动画容器 */ }
.slide-down-enter-active { transition: all 0.4s ease; }
.slide-down-leave-active { transition: all 0.3s ease; }
.slide-down-enter-from { opacity: 0; transform: translateY(-12px); }
.slide-down-leave-to { opacity: 0; transform: translateY(-8px); }

.reg-btn {
  width: 100%; height: 46px; font-size: 16px; font-weight: 600; border-radius: 10px;
  background: linear-gradient(135deg, #2563EB, #3B82F6); border: none;
  box-shadow: 0 4px 14px rgba(37,99,235,0.35); transition: all 0.3s;
}
.reg-btn:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(37,99,235,0.45); }
.reg-btn:active { transform: translateY(0); }
.form-footer { text-align: center; margin-top: 18px; color: #9CA3AF; font-size: 14px; }
.link { color: #2563EB; text-decoration: none; font-weight: 500; transition: color 0.2s; }
.link:hover { color: #1D4ED8; }
.copyright { position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%); color: rgba(255,255,255,0.48); font-size: 12px; z-index: 1; letter-spacing: 0.5px; }

/* ===== 响应式 ===== */
@media (max-width: 768px) {
  .register-card { flex-direction: column; width: 92%; min-height: auto; }
  .card-left { width: 100%; padding: 32px 24px; }
  .steps { display: none; }
  .card-right { padding: 28px 20px; }
}
</style>
