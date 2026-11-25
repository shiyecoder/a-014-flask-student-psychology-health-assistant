<template>
  <div class="login-page" :style="pageStyle">
    <!-- 动画背景 -->
    <div class="bg-layer">
      <div class="bg-circle c1"></div>
      <div class="bg-circle c2"></div>
      <div class="bg-circle c3"></div>
      <div class="wave-bottom">
        <svg viewBox="0 0 1440 320" preserveAspectRatio="none">
          <path fill="rgba(255,255,255,0.06)" d="M0,224L48,213.3C96,203,192,181,288,186.7C384,192,480,224,576,229.3C672,235,768,213,864,186.7C960,160,1056,128,1152,138.7C1248,149,1344,203,1392,229.3L1440,256L1440,320L0,320Z"/>
        </svg>
      </div>
    </div>

    <div class="login-card" :class="{ 'card-enter': mounted }">
      <!-- 左侧品牌面板 -->
      <div class="card-left">
        <div class="brand-content">
          <div class="logo-icon">
            <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
              <circle cx="24" cy="24" r="22" stroke="rgba(255,255,255,0.3)" stroke-width="2"/>
              <path d="M24 12C18 12 14 16.5 14 21c0 6 10 15 10 15s10-9 10-15c0-4.5-4-9-10-9z" fill="rgba(255,255,255,0.9)"/>
              <path d="M20 20h8M24 16v8" stroke="#2563EB" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
          </div>
          <h1 class="brand-title">心理健康助手</h1>
          <p class="brand-subtitle">基于情感分析的智能心理健康服务平台</p>
          <div class="divider"></div>
          <div class="features">
            <div class="feat"><el-icon><EditPen /></el-icon><span>心情树洞 · 记录每日情感变化</span></div>
            <div class="feat"><el-icon><TrendCharts /></el-icon><span>智能分析 · AI 情绪追踪预警</span></div>
            <div class="feat"><el-icon><Service /></el-icon><span>专业咨询 · 在线预约心理辅导</span></div>
            <div class="feat"><el-icon><DataAnalysis /></el-icon><span>量表评估 · 科学心理健康检测</span></div>
          </div>
        </div>
        <!-- 装饰圆环 -->
        <div class="deco-ring r1"></div>
        <div class="deco-ring r2"></div>
      </div>

      <!-- 右侧表单 -->
      <div class="card-right">
        <div class="form-area">
          <h2 class="form-title">欢迎回来</h2>
          <p class="form-desc">登录您的账号，开始心理健康之旅</p>
          <el-form ref="formRef" :model="form" :rules="rules" label-width="0" size="large" class="login-form">
            <el-form-item prop="username">
              <el-input v-model="form.username" placeholder="请输入用户名" prefix-icon="User" class="custom-input" />
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="form.password" type="password" placeholder="请输入密码" prefix-icon="Lock" show-password class="custom-input" @keyup.enter="handleLogin" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="loading" class="login-btn" @click="handleLogin">
                <span v-if="!loading">登 录</span>
                <span v-else>登录中...</span>
              </el-button>
            </el-form-item>
          </el-form>
          <div class="form-footer">
            <span>还没有账号？</span>
            <router-link to="/register" class="link">立即注册 →</router-link>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部版权 -->
    <div class="copyright">© 2026 大学生心理健康助手系统</div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { ElMessage } from 'element-plus'
import authBgUrl from '../assets/auth-mental-bg.svg'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)
const mounted = ref(false)
const pageStyle = {
  backgroundImage: `linear-gradient(135deg, rgba(7,20,36,0.78), rgba(19,46,74,0.56)), url(${authBgUrl})`
}
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

onMounted(() => { setTimeout(() => { mounted.value = true }, 50) })

async function handleLogin() {
  await formRef.value?.validate()
  loading.value = true
  try {
    const user = await userStore.login(form)
    ElMessage.success('登录成功')
    if (user.role === 'admin') router.push('/admin/dashboard')
    else if (user.role === 'counselor') router.push('/counselor/home')
    else router.push('/student/home')
  } catch (e) {
    // 已在拦截器中处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* ===== 背景层 ===== */
.login-page {
  min-height: 100vh; display: flex; align-items: center; justify-content: center; position: relative; overflow: hidden;
  background-color: #10253D;
  background-position: center;
  background-size: cover;
  background-repeat: no-repeat;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}
.login-page::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(255,255,255,0.06), transparent 28%, rgba(8,16,28,0.24));
  pointer-events: none;
}
.bg-layer { position: absolute; inset: 0; pointer-events: none; mix-blend-mode: screen; }
.bg-circle {
  position: absolute; border-radius: 50%; opacity: 0.08;
  background: radial-gradient(circle, #60A5FA, transparent);
}
.c1 { width: 600px; height: 600px; top: -200px; right: -100px; animation: float1 20s ease-in-out infinite; }
.c2 { width: 400px; height: 400px; bottom: -100px; left: -80px; animation: float2 25s ease-in-out infinite; }
.c3 { width: 300px; height: 300px; top: 40%; left: 20%; animation: float3 18s ease-in-out infinite; }
@keyframes float1 { 0%,100% { transform: translate(0,0); } 50% { transform: translate(-40px, 30px); } }
@keyframes float2 { 0%,100% { transform: translate(0,0); } 50% { transform: translate(30px, -40px); } }
@keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(20px, -20px) scale(1.1); } }
.wave-bottom { position: absolute; bottom: 0; left: 0; width: 100%; line-height: 0; }
.wave-bottom svg { width: 100%; height: 120px; }

/* ===== 主卡片 ===== */
.login-card {
  display: flex; width: 960px; min-height: 560px; border-radius: 20px; overflow: hidden; position: relative; z-index: 1;
  background: rgba(247, 250, 252, 0.92); backdrop-filter: blur(22px);
  box-shadow: 0 30px 90px rgba(1, 10, 20, 0.46), 0 0 0 1px rgba(255,255,255,0.14);
  opacity: 0; transform: translateY(30px) scale(0.97);
  transition: all 0.7s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.card-enter { opacity: 1; transform: translateY(0) scale(1); }

/* ===== 左侧面板 ===== */
.card-left {
  width: 420px; flex-shrink: 0; position: relative; overflow: hidden; padding: 50px 40px;
  background: linear-gradient(180deg, rgba(10,27,45,0.9), rgba(18,52,86,0.78));
  display: flex; align-items: center;
}
.brand-content { position: relative; z-index: 2; color: #fff; }
.logo-icon { margin-bottom: 20px; }
.brand-title { font-size: 31px; font-weight: 700; margin-bottom: 10px; letter-spacing: 1px; }
.brand-subtitle { font-size: 14px; opacity: 0.82; line-height: 1.8; max-width: 280px; }
.divider { width: 52px; height: 3px; background: linear-gradient(90deg, #AEE1FF, rgba(255,255,255,0.25)); border-radius: 2px; margin: 28px 0; }
.features { display: flex; flex-direction: column; gap: 18px; }
.feat { display: flex; align-items: center; gap: 14px; font-size: 14px; opacity: 0.92; transition: transform 0.3s, opacity 0.3s; }
.feat:hover { transform: translateX(6px); opacity: 1; }
.feat .el-icon { font-size: 20px; width: 38px; height: 38px; display: flex; align-items: center; justify-content: center; background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.14); border-radius: 12px; }
.deco-ring {
  position: absolute; border: 2px solid rgba(255,255,255,0.08); border-radius: 50%;
}
.r1 { width: 280px; height: 280px; bottom: -80px; right: -80px; animation: spin1 30s linear infinite; }
.r2 { width: 180px; height: 180px; top: -40px; right: 30px; animation: spin1 20s linear infinite reverse; }
@keyframes spin1 { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

/* ===== 右侧表单 ===== */
.card-right {
  flex: 1; display: flex; align-items: center; justify-content: center; padding: 50px 48px;
  background: linear-gradient(180deg, rgba(255,255,255,0.95), rgba(243,247,251,0.96));
}
.form-area { width: 100%; max-width: 340px; }
.form-title { font-size: 28px; font-weight: 700; color: #10253D; margin-bottom: 8px; }
.form-desc { font-size: 14px; color: #6B7A8C; margin-bottom: 32px; }
.login-form :deep(.el-input__wrapper) {
  border-radius: 10px; padding: 4px 12px;
  box-shadow: 0 0 0 1px #E5E7EB;
  transition: box-shadow 0.3s, border-color 0.3s;
}
.login-form :deep(.el-input__wrapper):hover {
  box-shadow: 0 0 0 1px #93C5FD;
}
.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px #2563EB, 0 0 16px rgba(37,99,235,0.1);
}
.login-btn {
  width: 100%; height: 46px; font-size: 16px; font-weight: 600; border-radius: 10px;
  background: linear-gradient(135deg, #2563EB, #3B82F6); border: none;
  box-shadow: 0 4px 14px rgba(37,99,235,0.35);
  transition: all 0.3s;
}
.login-btn:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(37,99,235,0.45); }
.login-btn:active { transform: translateY(0); }
.form-footer { text-align: center; margin-top: 20px; color: #9CA3AF; font-size: 14px; }
.link {
  color: #2563EB; text-decoration: none; font-weight: 500;
  transition: color 0.2s;
}
.link:hover { color: #1D4ED8; }

/* ===== 底部版权 ===== */
.copyright {
  position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%);
  color: rgba(255,255,255,0.48); font-size: 12px; z-index: 1; letter-spacing: 0.5px;
}

/* ===== 响应式 ===== */
@media (max-width: 768px) {
  .login-card { flex-direction: column; width: 92%; min-height: auto; }
  .card-left { width: 100%; padding: 36px 28px; }
  .features { display: none; }
  .card-right { padding: 32px 24px; }
}
</style>
