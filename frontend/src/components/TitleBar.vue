<template>
  <div class="title-bar" @dblclick="handleMaximize">
    <div class="title-bar-drag">
      <svg class="app-icon" width="16" height="16" viewBox="0 0 256 256">
        <rect width="256" height="256" rx="32" fill="#4A90D9"/>
        <text x="128" y="160" font-family="Arial, sans-serif" font-size="120" font-weight="bold" fill="white" text-anchor="middle">OK</text>
      </svg>
      <span class="title">Auto-OKR</span>
    </div>
    <div class="title-bar-controls">
      <button class="control-btn minimize" @click="minimize" title="最小化">
        <svg width="10" height="10" viewBox="0 0 10 10">
          <rect y="4" width="10" height="2" fill="currentColor"/>
        </svg>
      </button>
      <button class="control-btn maximize" @click="maximize" :title="isMaximized ? '还原' : '最大化'">
        <svg v-if="!isMaximized" width="10" height="10" viewBox="0 0 10 10">
          <rect x="1" y="1" width="8" height="8" fill="none" stroke="currentColor" stroke-width="1.5"/>
        </svg>
        <svg v-else width="10" height="10" viewBox="0 0 10 10">
          <rect x="3" y="1" width="6" height="6" fill="none" stroke="currentColor" stroke-width="1.5"/>
          <rect x="1" y="3" width="6" height="6" fill="var(--bg-secondary)" stroke="currentColor" stroke-width="1.5"/>
        </svg>
      </button>
      <button class="control-btn close" @click="close" title="关闭">
        <svg width="10" height="10" viewBox="0 0 10 10">
          <line x1="1" y1="1" x2="9" y2="9" stroke="currentColor" stroke-width="1.5"/>
          <line x1="9" y1="1" x2="1" y2="9" stroke="currentColor" stroke-width="1.5"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const isMaximized = ref(false)

const isElectron = window.electronAPI !== undefined

async function updateMaximizedState() {
  if (isElectron) {
    isMaximized.value = await window.electronAPI.isMaximized()
  }
}

function minimize() {
  if (isElectron) {
    window.electronAPI.minimizeWindow()
  }
}

function maximize() {
  if (isElectron) {
    window.electronAPI.maximizeWindow()
    setTimeout(updateMaximizedState, 100)
  }
}

function close() {
  if (isElectron) {
    window.electronAPI.closeWindow()
  }
}

function handleMaximize() {
  maximize()
}

onMounted(() => {
  updateMaximizedState()
})
</script>

<style scoped>
.title-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 32px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  user-select: none;
  -webkit-app-region: drag;
}

.title-bar-drag {
  flex: 1;
  padding-left: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.app-icon {
  width: 16px;
  height: 16px;
  border-radius: 4px;
}

.title {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
}

.title-bar-controls {
  display: flex;
  -webkit-app-region: no-drag;
}

.control-btn {
  width: 46px;
  height: 32px;
  border: none;
  background: transparent;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: background-color 0.1s;
}

.control-btn:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.control-btn.close:hover {
  background: #e81123;
  color: white;
}

.control-btn svg {
  width: 10px;
  height: 10px;
}
</style>
