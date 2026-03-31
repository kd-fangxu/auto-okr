<template>
  <div class="sidebar">
    <el-menu :default-active="activeMenu" router :collapse="false">
      <el-menu-item index="/projects">
        <el-icon><FolderOpened /></el-icon>
        <span>项目管理</span>
      </el-menu-item>

      <el-sub-menu index="/okr">
        <template #title>
          <el-icon><Document /></el-icon>
          <span>auto-okr</span>
        </template>
        <el-menu-item index="/okr/overview">
          <el-icon><DataLine /></el-icon>
          <span>概览</span>
        </el-menu-item>
        <el-menu-item index="/okr/reports">
          <el-icon><Document /></el-icon>
          <span>报告</span>
        </el-menu-item>
        <el-menu-item index="/okr/templates">
          <el-icon><Notebook /></el-icon>
          <span>模板</span>
        </el-menu-item>
        <el-menu-item index="/okr/tasks">
          <el-icon><Timer /></el-icon>
          <span>任务</span>
        </el-menu-item>
        <el-menu-item index="/okr/jira">
          <el-icon><Connection /></el-icon>
          <span>Jira 看板</span>
        </el-menu-item>
      </el-sub-menu>

      <el-sub-menu index="/ai">
        <template #title>
          <el-icon><Cpu /></el-icon>
          <span>AI生产线</span>
        </template>
        <el-menu-item index="/ai/pipelines">
          <el-icon><Operation /></el-icon>
          <span>流水线管理</span>
        </el-menu-item>
        <el-menu-item index="/ai/monitoring">
          <el-icon><Monitor /></el-icon>
          <span>任务监控</span>
        </el-menu-item>
      </el-sub-menu>
    </el-menu>

    <div class="sidebar-bottom">
      <el-menu :default-active="activeMenu" router>
        <el-menu-item index="/skills">
          <el-icon><MagicStick /></el-icon>
          <span>Skills</span>
        </el-menu-item>
        <el-menu-item index="/mcp-services">
          <el-icon><Connection /></el-icon>
          <span>MCP 服务</span>
        </el-menu-item>
        <el-menu-item index="/help">
          <el-icon><QuestionFilled /></el-icon>
          <span>帮助</span>
        </el-menu-item>
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span>设置</span>
        </el-menu-item>
      </el-menu>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { DataLine, FolderOpened, Document, Notebook, Timer, Connection, QuestionFilled, Setting, Cpu, Operation, Monitor, MagicStick } from '@element-plus/icons-vue'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style scoped>
.sidebar {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-secondary);
}

.el-menu {
  flex: 1;
  border-right: none;
  background: transparent !important;
  padding: 8px;
}

.el-menu-item {
  height: 36px;
  line-height: 36px;
  margin: 2px 0;
  border-radius: 6px;
  color: var(--text-secondary) !important;
  font-size: 13px;
  transition: all 0.15s;
}

.el-menu-item:hover {
  background: var(--bg-tertiary) !important;
  color: var(--text-primary) !important;
}

.el-menu-item.is-active {
  background: rgba(88, 166, 255, 0.15) !important;
  color: var(--accent-primary) !important;
}

.el-menu-item .el-icon {
  margin-right: 8px;
  font-size: 15px;
}

.sidebar-bottom {
  border-top: 1px solid var(--border-color);
}

.sidebar-bottom .el-menu {
  padding: 8px;
}

.el-sub-menu .el-menu-item {
  padding-left: 48px !important;
}

:deep(.el-sub-menu__title) {
  height: 36px;
  line-height: 36px;
  margin: 2px 0;
  border-radius: 6px;
  color: var(--text-secondary) !important;
  font-size: 13px;
}

:deep(.el-sub-menu__title:hover) {
  background: var(--bg-tertiary) !important;
  color: var(--text-primary) !important;
}

:deep(.el-sub-menu .el-menu) {
  background: transparent !important;
}

:deep(.el-sub-menu .el-menu-item) {
  height: 32px;
  line-height: 32px;
  margin: 1px 0;
  border-radius: 4px;
  color: var(--text-secondary) !important;
  font-size: 12px;
}

:deep(.el-sub-menu .el-menu-item:hover) {
  background: var(--bg-tertiary) !important;
  color: var(--text-primary) !important;
}

:deep(.el-sub-menu .el-menu-item.is-active) {
  background: rgba(88, 166, 255, 0.15) !important;
  color: var(--accent-primary) !important;
}

:deep(.el-sub-menu__icon-arrow) {
  color: var(--text-secondary) !important;
}
</style>
