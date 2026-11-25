/**
 * 路由配置
 * 根据角色动态加载不同的页面
 */
import { createRouter, createWebHistory } from 'vue-router'
import { getToken, getUser } from '../utils/auth'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue'), meta: { title: '登录' } },
  { path: '/register', name: 'Register', component: () => import('../views/Register.vue'), meta: { title: '注册' } },
  // 学生端 - 顶部导航布局
  {
    path: '/student',
    component: () => import('../views/layout/PortalLayout.vue'),
    children: [
      { path: '/profile', name: 'StudentProfile2', component: () => import('../views/profile/Profile.vue'), meta: { title: '个人中心' } },
      { path: 'home', name: 'StudentHome', component: () => import('../views/student/Home.vue'), meta: { title: '学生首页' } },
      { path: 'diary', name: 'DiaryList', component: () => import('../views/student/DiaryList.vue'), meta: { title: '我的日记' } },
      { path: 'diary/edit', name: 'DiaryEdit', component: () => import('../views/student/DiaryEdit.vue'), meta: { title: '发布日记' } },
      { path: 'diary/edit/:id', name: 'DiaryEditId', component: () => import('../views/student/DiaryEdit.vue'), meta: { title: '编辑日记' } },
      { path: 'diary/square', name: 'DiarySquare', component: () => import('../views/student/DiarySquare.vue'), meta: { title: '日记广场' } },
      { path: 'scale', name: 'ScaleList', component: () => import('../views/student/ScaleList.vue'), meta: { title: '量表列表' } },
      { path: 'scale/:id', name: 'ScaleAnswer', component: () => import('../views/student/ScaleAnswer.vue'), meta: { title: '测评作答' } },
      { path: 'assessment/history', name: 'AssessmentHistory', component: () => import('../views/student/AssessmentHistory.vue'), meta: { title: '测评历史' } },
      { path: 'assessment/:id', name: 'AssessmentReport', component: () => import('../views/student/AssessmentReport.vue'), meta: { title: '测评报告' } },
      { path: 'emotion', name: 'EmotionReport', component: () => import('../views/student/EmotionReport.vue'), meta: { title: '情绪报告' } },
      { path: 'resource', name: 'ResourceCenter', component: () => import('../views/student/ResourceCenter.vue'), meta: { title: '资源中心' } },
      { path: 'resource/:id', name: 'ResourceDetail', component: () => import('../views/student/ResourceDetail.vue'), meta: { title: '资源详情' } },
      { path: 'counselor', name: 'CounselorList', component: () => import('../views/student/CounselorList.vue'), meta: { title: '咨询师列表' } },
      { path: 'appointment', name: 'MyAppointments', component: () => import('../views/student/MyAppointments.vue'), meta: { title: '我的预约' } },
      { path: 'notification', name: 'StudentNotification', component: () => import('../views/common/Notifications.vue'), meta: { title: '消息通知' } },
    ]
  },
  // 咨询师端 - 顶部导航布局
  {
    path: '/counselor',
    component: () => import('../views/layout/PortalLayout.vue'),
    children: [
      { path: '/counselor-profile', name: 'CounselorProfile2', component: () => import('../views/profile/Profile.vue'), meta: { title: '个人中心' } },
      { path: 'home', name: 'CounselorHome', component: () => import('../views/counselor/Home.vue'), meta: { title: '咨询师首页' } },
      { path: 'schedule', name: 'ScheduleManage', component: () => import('../views/counselor/ScheduleManage.vue'), meta: { title: '排班管理' } },
      { path: 'appointment', name: 'CounselorAppointment', component: () => import('../views/counselor/AppointmentManage.vue'), meta: { title: '预约管理' } },
      { path: 'student-profile', name: 'StudentProfile', component: () => import('../views/counselor/StudentProfile.vue'), meta: { title: '学生档案' } },
      { path: 'notification', name: 'CounselorNotification', component: () => import('../views/common/Notifications.vue'), meta: { title: '消息通知' } },
    ]
  },
  // 管理员端 - 侧边栏布局
  {
    path: '/',
    component: () => import('../views/layout/Layout.vue'),
    redirect: '/redirect',
    children: [
      { path: '/profile', name: 'Profile', component: () => import('../views/profile/Profile.vue'), meta: { title: '个人中心' } },
      { path: '/admin/dashboard', name: 'Dashboard', component: () => import('../views/admin/Dashboard.vue'), meta: { title: '数据看板' } },
      { path: '/admin/student', name: 'StudentManage', component: () => import('../views/admin/StudentManage.vue'), meta: { title: '学生管理' } },
      { path: '/admin/alert', name: 'AlertList', component: () => import('../views/admin/AlertList.vue'), meta: { title: '重点关注' } },
      { path: '/admin/counselor', name: 'CounselorManage', component: () => import('../views/admin/CounselorManage.vue'), meta: { title: '咨询师管理' } },
      { path: '/admin/scale', name: 'ScaleManage', component: () => import('../views/admin/ScaleManage.vue'), meta: { title: '量表管理' } },
      { path: '/admin/resource', name: 'ResourceManage', component: () => import('../views/admin/ResourceManage.vue'), meta: { title: '资源管理' } },
      { path: '/admin/alert-config', name: 'AlertConfig', component: () => import('../views/admin/AlertConfig.vue'), meta: { title: '预警配置' } },
      { path: '/admin/data-report', name: 'DataReport', component: () => import('../views/admin/DataReport.vue'), meta: { title: '数据统计' } },
      { path: '/admin/menu', name: 'MenuManage', component: () => import('../views/admin/MenuManage.vue'), meta: { title: '菜单管理' } },
      { path: '/admin/role', name: 'RoleManage', component: () => import('../views/admin/RoleManage.vue'), meta: { title: '角色管理' } },
      { path: '/admin/notification', name: 'NotificationManage', component: () => import('../views/admin/NotificationManage.vue'), meta: { title: '通知管理' } },
    ]
  },
  // 根据角色重定向
  {
    path: '/redirect',
    redirect: () => {
      const user = getUser()
      if (!user) return '/login'
      if (user.role === 'admin') return '/admin/dashboard'
      if (user.role === 'counselor') return '/counselor/home'
      return '/student/home'
    }
  },
  { path: '/:pathMatch(.*)*', redirect: '/redirect' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  document.title = (to.meta.title || '心理健康助手') + ' - 大学生心理健康助手系统'
  const token = getToken()
  if (to.path === '/login' || to.path === '/register') {
    token ? next('/redirect') : next()
  } else {
    token ? next() : next('/login')
  }
})

export default router
