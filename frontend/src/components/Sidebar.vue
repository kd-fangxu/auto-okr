<template>
  <div class="sidebar">
    <el-menu :default-active="activeMenu" router>
      <el-menu-item index="/">
        <el-icon><DataLine /></el-icon>
        <span>仪表盘</span>
      </el-menu-item>
      <el-menu-item index="/projects">
        <el-icon><FolderOpened /></el-icon>
        <span>项目</span>
      </el-menu-item>
      <el-menu-item index="/reports">
        <el-icon><Document /></el-icon>
        <span>报告</span>
      </el-menu-item>
      <el-menu-item index="/templates">
        <el-icon><Notebook /></el-icon>
        <span>模板</span>
      </el-menu-item>
      <el-menu-item index="/tasks">
        <el-icon><Timer /></el-icon>
        <span>任务</span>
      </el-menu-item>
      <el-menu-item index="/mcp-services">
        <el-icon><Connection /></el-icon>
        <span>MCP 服务</span>
      </el-menu-item>
    </el-menu>
    <div class="sidebar-bottom">
      <el-menu :default-active="activeMenu" router>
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
import { DataLine, FolderOpened, Document, Notebook, Timer, Connection, QuestionFilled, Setting } from '@element-plus/icons-vue'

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
</style>
