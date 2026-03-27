import axios from 'axios'

const isDev = import.meta.env.DEV

let cachedBaseURL: string | null = null

async function getBaseURL(): Promise<string> {
  if (cachedBaseURL) {
    return cachedBaseURL
  }
  
  if (isDev) {
    cachedBaseURL = '/api'
    console.log('API: Using dev baseURL:', cachedBaseURL)
    return cachedBaseURL
  }
  
  // 生产模式：从 Electron 获取端口
  console.log('API: Checking electronAPI', window.electronAPI)
  if (window.electronAPI?.getBackendPort) {
    const port = await window.electronAPI.getBackendPort()
    cachedBaseURL = `http://127.0.0.1:${port}/api`
    console.log('API: Using electron port:', port, 'baseURL:', cachedBaseURL)
    return cachedBaseURL
  }
  
  cachedBaseURL = 'http://127.0.0.1:8000/api'
  console.log('API: Using default baseURL:', cachedBaseURL)
  return cachedBaseURL
}

const api = axios.create({
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 添加请求拦截器，动态设置 baseURL
api.interceptors.request.use(async (config) => {
  const baseURL = await getBaseURL()
  config.baseURL = baseURL
  console.log('API Request:', config.method?.toUpperCase(), config.baseURL + config.url)
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export default api