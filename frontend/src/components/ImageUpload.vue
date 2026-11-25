<template>
  <!-- 图片上传组件 -->
  <el-upload
    :action="uploadUrl"
    :headers="headers"
    :show-file-list="!single"
    :file-list="fileList"
    :on-success="handleSuccess"
    :on-remove="handleRemove"
    :before-upload="beforeUpload"
    :limit="limit"
    :class="{ 'single-upload': single }"
    accept="image/*"
    list-type="picture-card"
  >
    <template v-if="single && modelValue">
      <img :src="modelValue" class="upload-preview" />
    </template>
    <el-icon v-else><Plus /></el-icon>
  </el-upload>
</template>

<script setup>
import { computed } from 'vue'
import { getToken } from '../utils/auth'
import { ElMessage } from 'element-plus'

const props = defineProps({
  modelValue: { type: [String, Array], default: '' },
  single: { type: Boolean, default: false },
  limit: { type: Number, default: 5 }
})
const emit = defineEmits(['update:modelValue'])

const uploadUrl = '/api/upload/image'
const headers = computed(() => ({ Authorization: 'Bearer ' + getToken() }))

const fileList = computed(() => {
  if (props.single) return []
  if (Array.isArray(props.modelValue)) {
    return props.modelValue.map((url, i) => ({ name: 'img' + i, url }))
  }
  return []
})

function beforeUpload(file) {
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5
  if (!isImage) { ElMessage.error('只能上传图片'); return false }
  if (!isLt5M) { ElMessage.error('图片不能超过5MB'); return false }
  return true
}

function handleSuccess(res) {
  if (res.code === 200) {
    if (props.single) {
      emit('update:modelValue', res.data.url)
    } else {
      const list = Array.isArray(props.modelValue) ? [...props.modelValue] : []
      list.push(res.data.url)
      emit('update:modelValue', list)
    }
    ElMessage.success('上传成功')
  }
}

function handleRemove(file) {
  if (!props.single && Array.isArray(props.modelValue)) {
    const list = props.modelValue.filter(url => url !== file.url)
    emit('update:modelValue', list)
  }
}
</script>

<style scoped>
.single-upload :deep(.el-upload--picture-card) { width: 100px; height: 100px; border-radius: 50%; overflow: hidden; }
.upload-preview { width: 100%; height: 100%; object-fit: cover; }
</style>
