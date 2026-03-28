<template>
  <div class="coming-soon">
    <el-empty description="功能即将上线">
      <template #image>
        <el-icon :size="80" class="coming-soon-icon"><Cpu /></el-icon>
      </template>
      <h2>AI生产线</h2>
      <p>该功能正在紧张开发中，敬请期待...</p>
    </el-empty>
  </div>
</template>

<script setup lang="ts">
import { Cpu } from '@element-plus/icons-vue'
</script>

<style scoped>
.coming-soon {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
}

.coming-soon-icon {
  color: var(--text-secondary);
  opacity: 0.5;
}

h2 {
  margin: 16px 0 8px;
  color: var(--text-primary);
}

p {
  color: var(--text-secondary);
}
</style>
