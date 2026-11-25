import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getToken } from './auth'

function parseFilename(contentDisposition, fallbackName) {
  if (!contentDisposition) return fallbackName
  const utf8Match = contentDisposition.match(/filename\*=UTF-8''([^;]+)/i)
  if (utf8Match && utf8Match[1]) return decodeURIComponent(utf8Match[1])
  const plainMatch = contentDisposition.match(/filename="?([^";]+)"?/i)
  if (plainMatch && plainMatch[1]) return decodeURIComponent(plainMatch[1])
  return fallbackName
}

export async function downloadWithAuth(url, fallbackName = 'download') {
  try {
    const token = getToken()
    const response = await axios.get(url, {
      responseType: 'blob',
      headers: token ? { Authorization: 'Bearer ' + token } : {}
    })
    const fileName = parseFilename(response.headers['content-disposition'], fallbackName)
    const blobUrl = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = fileName
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(blobUrl)
  } catch (error) {
    ElMessage.error('下载失败')
    throw error
  }
}