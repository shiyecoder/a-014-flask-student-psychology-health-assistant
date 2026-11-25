/**
 * 用户状态管理 (Pinia)
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import request from '../utils/request'
import { getToken, setToken, removeToken, getUser, setUser } from '../utils/auth'

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref(getToken() || '')
  const userInfo = ref(getUser() || {})
  const menus = ref([])

  // 登录
  async function login(loginData) {
    const res = await request.post('/auth/login', loginData)
    token.value = res.data.token
    userInfo.value = res.data.user
    setToken(res.data.token)
    setUser(res.data.user)
    return res.data.user
  }

  // 获取用户信息
  async function fetchUserInfo() {
    const res = await request.get('/auth/info')
    userInfo.value = res.data
    setUser(res.data)
    return res.data
  }

  // 获取菜单
  async function fetchMenus() {
    const res = await request.get('/system/menu/user')
    menus.value = res.data
    return res.data
  }

  // 退出登录
  function logout() {
    token.value = ''
    userInfo.value = {}
    menus.value = []
    removeToken()
  }

  // 更新头像
  function updateAvatar(avatar) {
    userInfo.value.avatar = avatar
    setUser(userInfo.value)
  }

  return { token, userInfo, menus, login, fetchUserInfo, fetchMenus, logout, updateAvatar }
})
