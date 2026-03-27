<template>
  <div class="loading-container">
    <div class="loading-content">
      <svg class="loading-icon" width="64" height="64" viewBox="0 0 256 256">
        <rect width="256" height="256" rx="32" fill="#4A90D9"/>
        <text x="128" y="165" font-family="Arial, sans-serif" font-size="110" font-weight="bold" fill="white" text-anchor="middle">OK</text>
      </svg>
      <h2 class="loading-title">Auto-OKR</h2>
      <p class="loading-subtitle">AI 驱动的工作报告生成器</p>
      <div class="loading-progress">
        <div class="progress-bar" :style="{ width: progress + '%' }"></div>
      </div>
      <p class="loading-status">{{ status }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const emit = defineEmits(['ready'])

const progress = ref(0)
const status = ref('正在启动服务...')

const isElectron = window.electronAPI !== undefined

async function checkBackend() {
  const port = isElectron 
    ? await window.electronAPI.getBackendPort()
    : 8000
  
  const checkStatus = async (retries: number): Promise<boolean> => {
    if (retries <= 0) {
      status.value = '服务启动超时，请重启应用'
      return false
    }

    try {
      const response = await fetch(`http://127.0.0.1:${port}/`)
      if (response.ok) {
        progress.value = 100
        status.value = '启动完成'
        setTimeout(() => emit('ready'), 300)
        return true
      }
    } catch (e) {
      progress.value = Math.min(90, (30 - retries) * 3)
      status.value = '正在启动后端服务...'
    }
    
    await new Promise(resolve => setTimeout(resolve, 500))
    return checkStatus(retries - 1)
  }

  await checkStatus(30)
}

onMounted(() => {
  progress.value = 10
  status.value = '正在初始化...'
  setTimeout(checkBackend, 100)
})
</script>

<style scoped>
.loading-container {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--bg-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.loading-content {
  text-align: center;
}

.loading-icon {
  border-radius: 16px;
  margin-bottom: 24px;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.05); opacity: 0.8; }
}

.loading-title {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.loading-subtitle {
  font-size: 14px;
  color: var(--text-muted);
  margin: 0 0 32px 0;
}

.loading-progress {
  width: 200px;
  height: 3px;
  background: var(--bg-tertiary);
  border-radius: 2px;
  margin: 0 auto 16px auto;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background: var(--accent-primary);
  border-radius: 2px;
  transition: width 0.3s ease;
}

.loading-status {
  font-size: 12px;
  color: var(--text-muted);
  margin: 0;
}
</style>
