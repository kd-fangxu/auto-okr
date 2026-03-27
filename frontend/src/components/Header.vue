<template>
  <div class="header">
    <div class="header-left">
      <el-breadcrumb separator="/">
        <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
        <el-breadcrumb-item v-if="route.meta.title">{{ route.meta.title }}</el-breadcrumb-item>
      </el-breadcrumb>
    </div>
    <div class="header-right">
      <el-button link size="small" @click="refreshPage">
        <el-icon><Refresh /></el-icon>
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()

const refreshPage = () => {
  window.location.reload()
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

:deep(.el-breadcrumb__inner),
:deep(.el-breadcrumb__separator) {
  color: var(--text-secondary) !important;
}

:deep(.el-breadcrumb__inner a) {
  color: var(--text-secondary) !important;
}

:deep(.el-breadcrumb__inner a:hover) {
  color: var(--text-primary) !important;
}
</style>
