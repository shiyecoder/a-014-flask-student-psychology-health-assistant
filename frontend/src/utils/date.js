/**
 * 全局时间格式化工具函数
 * 统一处理系统中所有时间格式
 */

/**
 * 格式化时间
 * @param {string|Date} time - 时间字符串或Date对象
 * @param {string} fmt - 格式化模板，默认 'YYYY-MM-DD HH:mm:ss'
 * @returns {string} 格式化后的时间字符串
 */
export function formatTime(time, fmt = 'YYYY-MM-DD HH:mm:ss') {
  if (!time) return ''
  const date = typeof time === 'string' ? new Date(time.replace(/-/g, '/')) : new Date(time)
  if (isNaN(date.getTime())) return ''

  const map = {
    'YYYY': date.getFullYear(),
    'MM': String(date.getMonth() + 1).padStart(2, '0'),
    'DD': String(date.getDate()).padStart(2, '0'),
    'HH': String(date.getHours()).padStart(2, '0'),
    'mm': String(date.getMinutes()).padStart(2, '0'),
    'ss': String(date.getSeconds()).padStart(2, '0')
  }
  let result = fmt
  for (const [key, val] of Object.entries(map)) {
    result = result.replace(key, val)
  }
  return result
}

/**
 * 格式化为日期（不含时间）
 */
export function formatDate(time) {
  return formatTime(time, 'YYYY-MM-DD')
}

/**
 * 格式化为相对时间（几分钟前、几小时前等）
 */
export function formatRelative(time) {
  if (!time) return ''
  const now = new Date()
  const date = new Date(time.replace(/-/g, '/'))
  const diff = (now - date) / 1000

  if (diff < 60) return '刚刚'
  if (diff < 3600) return Math.floor(diff / 60) + '分钟前'
  if (diff < 86400) return Math.floor(diff / 3600) + '小时前'
  if (diff < 604800) return Math.floor(diff / 86400) + '天前'
  return formatTime(time, 'YYYY-MM-DD')
}

/**
 * 获取星期几
 */
export function getWeekday(num) {
  const days = ['', '周一', '周二', '周三', '周四', '周五', '周六', '周日']
  return days[num] || ''
}
