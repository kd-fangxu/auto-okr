<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>仪表盘</h2>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <router-link to="/projects" class="stat-box">
        <div class="stat-number">{{ projectStore.projects.length }}</div>
        <div class="stat-label">项目</div>
      </router-link>
      <router-link to="/reports" class="stat-box">
        <div class="stat-number">{{ reportStore.reports.length }}</div>
        <div class="stat-label">报告</div>
      </router-link>
      <router-link to="/tasks" class="stat-box">
        <div class="stat-number">{{ enabledTasksCount }}</div>
        <div class="stat-label">定时任务</div>
      </router-link>
    </div>

    <!-- 主要内容区 -->
    <div class="main-content">
      <!-- 最近报告 -->
      <div class="box">
        <div class="box-header">
          <h3>最近报告</h3>
          <router-link to="/reports" class="link">查看全部</router-link>
        </div>
        <div class="box-body">
          <div
            v-for="report in recentReports"
            :key="report.id"
            class="report-item"
            @click="$router.push('/reports')"
          >
            <div class="report-left">
              <span class="report-title">{{ report.project_name }}</span>
              <span class="report-time">{{ formatDate(report.created_at) }}</span>
            </div>
            <span class="report-type" :class="report.type">{{ reportStore.getTypeName(report.type) }}</span>
          </div>
          <div v-if="recentReports.length === 0" class="empty">
            暂无报告
          </div>
        </div>
      </div>

      <!-- 快捷操作 -->
      <div class="box">
        <div class="box-header">
          <h3>快捷操作</h3>
        </div>
        <div class="box-body actions">
          <router-link to="/projects" class="action-btn">
            <el-icon><Plus /></el-icon>
            添加项目
          </router-link>
          <router-link to="/reports" class="action-btn">
            <el-icon><Document /></el-icon>
            生成报告
          </router-link>
          <router-link to="/templates" class="action-btn">
            <el-icon><Edit /></el-icon>
            编辑模板
          </router-link>
          <router-link to="/settings" class="action-btn">
            <el-icon><Setting /></el-icon>
            模型设置
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts">
export default {
  name: 'Dashboard',
}
</script>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { Plus, Document, Edit, Setting } from '@element-plus/icons-vue'
import { useProjectStore } from '../../stores/project'
import { useReportStore } from '../../stores/report'
import { useTaskStore } from '../../stores/task'

const projectStore = useProjectStore()
const reportStore = useReportStore()
const taskStore = useTaskStore()

const enabledTasksCount = computed(() => {
  return taskStore.tasks.filter(t => t.enabled).length
})

const recentReports = computed(() => {
  return reportStore.reports.slice(0, 6)
})

const formatDate = (dateStr: string) => {
  if (!dateStr) return ''
  return dateStr.split(' ')[0]
}

onMounted(async () => {
  console.log('Dashboard: fetching data...')
  await Promise.all([
    projectStore.fetchProjects(),
    reportStore.fetchReports(),
    taskStore.fetchTasks(),
  ])
})
</script>

<style scoped>
.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 400;
  color: var(--text-primary);
  margin: 0;
}

/* 统计卡片 */
.stats-row {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.stat-box {
  flex: 1;
  padding: 16px 20px;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-card);
  text-decoration: none;
  transition: border-color 0.2s;
}

.stat-box:hover {
  border-color: var(--accent-primary);
}

.stat-number {
  font-size: 28px;
  font-weight: 300;
  color: var(--text-primary);
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* 内容布局 */
.main-content {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 20px;
}

.box {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  overflow: hidden;
}

.box-header {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.box-header h3 {
  font-size: 16px;
  font-weight: 500;
  margin: 0;
}

.link {
  font-size: 13px;
  color: var(--accent-primary);
  text-decoration: none;
}

.box-body {
  padding: 8px 0;
}

/* 最近报告列表 */
.report-item {
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: background 0.2s;
}

.report-item:hover {
  background: var(--bg-hover);
}

.report-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.report-title {
  font-size: 14px;
  color: var(--text-primary);
}

.report-time {
  font-size: 12px;
  color: var(--text-muted);
}

.report-type {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  background: var(--bg-hover);
  color: var(--text-muted);
}

.report-type.daily { color: #2da44e; background: rgba(45, 164, 78, 0.1); }
.report-type.weekly { color: #bf8700; background: rgba(191, 135, 0, 0.1); }
.report-type.monthly { color: #cf222e; background: rgba(207, 34, 46, 0.1); }

.empty {
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  font-size: 14px;
}

/* 快捷操作 */
.actions {
  display: flex;
  flex-direction: column;
  padding: 8px;
  gap: 4px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  text-decoration: none;
  color: var(--text-primary);
  font-size: 14px;
  border-radius: 6px;
  transition: background 0.2s;
}

.action-btn:hover {
  background: var(--bg-hover);
}

.action-btn .el-icon {
  font-size: 16px;
  color: var(--text-muted);
}
</style>
