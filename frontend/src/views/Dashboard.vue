<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>仪表盘</h2>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <router-link to="/projects" class="stat-box">
        <div class="stat-number">{{ stats.projectCount }}</div>
        <div class="stat-label">项目</div>
      </router-link>
      <router-link to="/reports" class="stat-box">
        <div class="stat-number">{{ stats.reportCount }}</div>
        <div class="stat-label">报告</div>
      </router-link>
      <router-link to="/tasks" class="stat-box">
        <div class="stat-number">{{ stats.taskCount }}</div>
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
            <span class="report-type" :class="report.type">{{ getTypeName(report.type) }}</span>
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
import { ref, onMounted } from 'vue'
import api from '../api'

const stats = ref({
  projectCount: 0,
  reportCount: 0,
  taskCount: 0,
})

const recentReports = ref<any[]>([])

const getTypeName = (type: string) => {
  const map: Record<string, string> = {
    daily: '日报',
    weekly: '周报',
    monthly: '月报',
  }
  return map[type] || type
}

const formatDate = (dateStr: string) => {
  if (!dateStr) return ''
  return dateStr.split(' ')[0]
}

const fetchData = async () => {
  try {
    console.log('Dashboard: fetching data...')
    const [projects, reports, tasks] = await Promise.all([
      api.get('/projects'),
      api.get('/reports?limit=6'),
      api.get('/scheduled-tasks'),
    ])

    console.log('Dashboard: projects', projects.data)
    console.log('Dashboard: reports', reports.data)
    console.log('Dashboard: tasks', tasks.data)

    stats.value.projectCount = projects.data.length
    stats.value.reportCount = reports.data.length
    stats.value.taskCount = tasks.data.filter((t: any) => t.enabled).length
    recentReports.value = reports.data

    console.log('Dashboard: stats', stats.value)
  } catch (error) {
    console.error('Dashboard: Failed to fetch data:', error)
  }
}

onMounted(() => {
  fetchData()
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
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* 主内容区 */
.main-content {
  display: flex;
  gap: 16px;
}

.box {
  flex: 1;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-card);
  display: flex;
  flex-direction: column;
}

.box-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-color);
}

.box-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.link {
  font-size: 12px;
  color: var(--accent-primary);
  text-decoration: none;
}

.link:hover {
  text-decoration: underline;
}

.box-body {
  flex: 1;
  padding: 0;
}

/* 报告列表 */
.report-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 16px;
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
  transition: background 0.15s;
}

.report-item:last-child {
  border-bottom: none;
}

.report-item:hover {
  background: var(--bg-tertiary);
}

.report-left {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.report-title {
  font-size: 13px;
  color: var(--text-primary);
}

.report-time {
  font-size: 11px;
  color: var(--text-muted);
}

.report-type {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 12px;
  font-weight: 500;
}

.report-type.daily {
  background: rgba(63, 185, 80, 0.15);
  color: var(--accent-success);
}

.report-type.weekly {
  background: rgba(210, 153, 34, 0.15);
  color: var(--accent-warning);
}

.report-type.monthly {
  background: rgba(248, 81, 73, 0.15);
  color: var(--accent-danger);
}

.empty {
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}

/* 快捷操作 */
.actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1px;
  background: var(--border-color);
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px;
  background: var(--bg-card);
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 13px;
  transition: background 0.15s, color 0.15s;
}

.action-btn:hover {
  background: var(--bg-tertiary);
  color: var(--accent-primary);
}

.action-btn .el-icon {
  font-size: 16px;
}
</style>
