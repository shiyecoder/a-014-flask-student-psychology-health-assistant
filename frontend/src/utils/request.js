/**
 * Axios请求封装
 * 统一处理请求拦截、响应拦截、错误处理
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getToken, removeToken } from './auth'
import router from '../router'

// 创建axios实例
const request = axios.create({
  baseURL: '/api',
  timeout: 30000
})

// 请求拦截器 - 添加token
request.interceptors.request.use(config => {
  const token = getToken()
  if (token) {
    config.headers['Authorization'] = 'Bearer ' + token
  }
  return config
}, error => Promise.reject(error))

// 响应拦截器 - 统一错误处理
request.interceptors.response.use(response => {
  const res = response.data
  if (res.code === 200) {
    return res
  }
  // 业务错误
  ElMessage.error(res.msg || '请求失败')
  return Promise.reject(new Error(res.msg))
}, error => {
  if (error.response) {
    const status = error.response.status
    if (status === 401) {
      ElMessage.error('登录已过期，请重新登录')
      removeToken()
      router.push('/login')
    } else if (status === 403) {
      ElMessage.error('没有权限')
    } else {
      ElMessage.error(error.response.data?.msg || '服务器错误')
    }
  } else {
    ElMessage.error('网络连接失败')
  }
  return Promise.reject(error)
})

export default request
