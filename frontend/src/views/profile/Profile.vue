<template>
  <!-- 个人中心 -->
  <div class="profile-page">
    <el-card class="profile-card">
      <template #header><span class="card-title">个人信息</span></template>
      <div class="avatar-section">
        <el-avatar :size="80" :src="avatarUrl || userInfo.avatar || ''" class="big-avatar">
          {{ (userInfo.realName || userInfo.username || '').charAt(0) }}
        </el-avatar>
        <div class="avatar-upload">
          <ImageUpload v-model="avatarUrl" :single="true" />
          <el-button type="primary" size="small" @click="saveAvatar" v-if="avatarUrl && avatarUrl !== userInfo.avatar">保存头像</el-button>
        </div>
      </div>
      <el-form :model="form" label-width="100px" style="max-width: 500px; margin-top: 20px;">
        <el-form-item label="用户名">
          <el-input :value="userInfo.username" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-tag>{{ roleMap[userInfo.role] }}</el-tag>
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="form.realName" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
        <!-- 学生特有字段 -->
        <template v-if="userInfo.role === 'student'">
          <el-form-item label="学号"><el-input v-model="form.studentNo" /></el-form-item>
          <el-form-item label="学院"><el-input v-model="form.college" /></el-form-item>
          <el-form-item label="班级"><el-input v-model="form.className" /></el-form-item>
          <el-form-item label="年级"><el-input v-model="form.grade" /></el-form-item>
          <el-form-item label="性别">
            <el-select v-model="form.gender" style="width: 160px"><el-option label="男" value="男" /><el-option label="女" value="女" /></el-select>
          </el-form-item>
        </template>
        <!-- 咨询师特有字段 -->
        <template v-if="userInfo.role === 'counselor'">
          <el-form-item label="工号"><el-input v-model="form.staffNo" /></el-form-item>
          <el-form-item label="擅长领域"><el-input v-model="form.specialty" /></el-form-item>
          <el-form-item label="职称"><el-input v-model="form.title" /></el-form-item>
          <el-form-item label="个人简介"><el-input v-model="form.bio" type="textarea" :rows="3" /></el-form-item>
        </template>
        <el-form-item><el-button type="primary" @click="saveProfile">保存修改</el-button></el-form-item>
      </el-form>
    </el-card>

    <el-card class="profile-card" style="margin-top: 16px;">
      <template #header><span class="card-title">修改密码</span></template>
      <el-form :model="pwdForm" label-width="100px" style="max-width: 500px;">
        <el-form-item label="原密码"><el-input v-model="pwdForm.oldPassword" type="password" show-password /></el-form-item>
        <el-form-item label="新密码"><el-input v-model="pwdForm.newPassword" type="password" show-password /></el-form-item>
        <el-form-item label="确认密码"><el-input v-model="pwdForm.confirmPassword" type="password" show-password /></el-form-item>
        <el-form-item><el-button type="primary" @click="changePassword">修改密码</el-button></el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '../../store/user'
import request from '../../utils/request'
import { ElMessage } from 'element-plus'
import ImageUpload from '../../components/ImageUpload.vue'

const userStore = useUserStore()
const userInfo = ref({})
const avatarUrl = ref('')
const form = reactive({})
const pwdForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })
const roleMap = { admin: '管理员', counselor: '咨询师', student: '学生' }

onMounted(async () => {
  const res = await request.get('/auth/info')
  userInfo.value = res.data
  avatarUrl.value = res.data.avatar || ''
  Object.assign(form, res.data, { avatar: res.data.avatar || '' })
})

async function saveAvatar() {
  const res = await request.post('/auth/avatar', { avatar: avatarUrl.value })
  userInfo.value = res.data
  avatarUrl.value = res.data.avatar || avatarUrl.value
  Object.assign(form, res.data, { avatar: res.data.avatar || '' })
  userStore.updateAvatar(res.data.avatar || avatarUrl.value)
  ElMessage.success('头像更新成功')
}

async function saveProfile() {
  const res = await request.put('/auth/profile', { ...form, avatar: avatarUrl.value || form.avatar || '' })
  userInfo.value = res.data
  avatarUrl.value = res.data.avatar || ''
  Object.assign(form, res.data, { avatar: res.data.avatar || '' })
  userStore.updateAvatar(res.data.avatar || '')
  await userStore.fetchUserInfo()
  ElMessage.success('保存成功')
}

async function changePassword() {
  if (pwdForm.newPassword !== pwdForm.confirmPassword) {
    return ElMessage.error('两次密码不一致')
  }
  await request.put('/auth/password', pwdForm)
  ElMessage.success('密码修改成功')
  pwdForm.oldPassword = ''; pwdForm.newPassword = ''; pwdForm.confirmPassword = ''
}
</script>

<style scoped>
.profile-page { max-width: 800px; }
.profile-card { border-radius: 8px; }
.card-title { font-weight: 600; font-size: 16px; }
.avatar-section { display: flex; align-items: center; gap: 24px; }
.big-avatar { background: #2563EB; color: #fff; font-size: 28px; }
</style>
