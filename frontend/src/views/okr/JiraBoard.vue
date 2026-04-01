<template>
  <div class="jira-board">
    <div class="page-header">
      <h2>Jira 看板</h2>
      <div class="header-actions">
        <span class="issue-count" v-if="issues.length > 0">共 {{ issues.length }} 条</span>
        <el-button @click="loadIssues" :loading="loading" size="small">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
        <el-popover placement="bottom-end" :width="200" trigger="click">
          <template #reference>
            <el-button size="small">
              <el-icon><Setting /></el-icon>
              列设置
            </el-button>
          </template>
          <div class="column-settings">
            <el-checkbox-group v-model="visibleColumns" @change="saveColumnSettings">
              <el-checkbox
                v-for="col in allColumns"
                :key="col.key"
                :value="col.key"
                :label="col.label"
              />
            </el-checkbox-group>
          </div>
        </el-popover>
      </div>
    </div>

    <!-- 预设查询切换 -->
    <div class="query-tabs">
      <el-button
        v-for="q in queries"
        :key="q.name"
        :type="activeQuery === q.name ? 'primary' : 'default'"
        size="small"
        @click="switchQuery(q.name)"
        :loading="loading && activeQuery === q.name"
      >
        {{ q.description }}
      </el-button>
    </div>

    <!-- 筛选工具栏 -->
    <div class="filter-toolbar">
      <div class="filter-row">
        <el-select
          v-model="filters.status"
          multiple
          collapse-tags
          collapse-tags-tooltip
          placeholder="状态"
          clearable
          size="small"
          style="width: 160px"
          @change="applyFilters"
        >
          <el-option label="新增" value="新增" />
          <el-option label="待办" value="待办" />
          <el-option label="开发中" value="开发中" />
          <el-option label="开发完成" value="开发完成" />
          <el-option label="联调中" value="联调中" />
          <el-option label="Review" value="review" />
          <el-option label="测试中" value="测试中" />
          <el-option label="暂缓" value="暂缓" />
          <el-option label="关闭" value="关闭" />
        </el-select>

        <el-select
          v-model="filters.type"
          multiple
          collapse-tags
          collapse-tags-tooltip
          placeholder="类型"
          clearable
          size="small"
          style="width: 160px"
          @change="applyFilters"
        >
          <el-option label="Bug" value="BUG及数据问题" />
          <el-option label="编码任务" value="编码任务" />
          <el-option label="需求" value="需求" />
          <el-option label="Story" value="Story" />
          <el-option label="Task" value="Task" />
          <el-option label="Epic" value="Epic" />
          <el-option label="Sub-task" value="Sub-task" />
        </el-select>

        <el-select
          v-model="filters.priority"
          multiple
          collapse-tags
          collapse-tags-tooltip
          placeholder="优先级"
          clearable
          size="small"
          style="width: 140px"
          @change="applyFilters"
        >
          <el-option label="紧急" value="紧急" />
          <el-option label="高" value="高" />
          <el-option label="中" value="中" />
          <el-option label="低" value="低" />
        </el-select>

        <el-select
          v-model="filters.project"
          multiple
          collapse-tags
          collapse-tags-tooltip
          placeholder="项目"
          clearable
          size="small"
          style="width: 160px"
          @change="applyFilters"
        >
          <el-option
            v-for="p in availableProjects"
            :key="p"
            :label="p"
            :value="p"
          />
        </el-select>

        <el-select
          v-model="filters.assignee"
          multiple
          collapse-tags
          collapse-tags-tooltip
          placeholder="经办人"
          clearable
          size="small"
          style="width: 160px"
          @change="applyFilters"
        >
          <el-option
            v-for="a in availableAssignees"
            :key="a"
            :label="a"
            :value="a"
          />
        </el-select>

        <el-select
          v-model="filters.timeRange"
          placeholder="更新时间"
          clearable
          size="small"
          style="width: 140px"
          @change="applyFilters"
        >
          <el-option label="今天" value="today" />
          <el-option label="最近3天" value="3days" />
          <el-option label="最近7天" value="7days" />
          <el-option label="最近30天" value="30days" />
        </el-select>

        <el-button
          v-if="hasActiveFilters"
          size="small"
          @click="clearFilters"
        >
          清除筛选
        </el-button>
      </div>
    </div>

    <!-- 自定义 JQL -->
    <div class="jql-bar">
      <el-input
        v-model="customJql"
        placeholder="输入自定义 JQL 查询..."
        size="small"
        @keyup.enter="executeCustomJql"
      >
        <template #prepend>JQL</template>
      </el-input>
      <el-button
        type="primary"
        size="small"
        @click="executeCustomJql"
        :loading="loading"
      >
        执行
      </el-button>
    </div>

    <!-- 未配置提示 -->
    <el-alert
      v-if="!configured && !loading"
      title="Jira 未配置"
      type="warning"
      description="请先在设置页面配置 Jira 连接信息"
      show-icon
      :closable="false"
      style="margin-bottom: 16px"
    >
      <template #default>
        <el-button type="primary" size="small" @click="$router.push('/settings')">
          前往设置
        </el-button>
      </template>
    </el-alert>

    <!-- 批量操作工具栏 -->
    <div v-if="selectedRows.length > 0" class="batch-toolbar">
      <span class="batch-count">已选择 {{ selectedRows.length }} 项</span>
      <el-dropdown @command="handleBatchAction">
        <el-button type="primary" size="small">
          批量操作 <el-icon class="el-icon--right"><ArrowDown /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item
              v-for="t in availableBatchTransitions"
              :key="t.id"
              :command="t.id"
            >
              <el-icon><Right /></el-icon>
              {{ t.name }}
            </el-dropdown-item>
            <el-dropdown-item command="export" divided>
              <el-icon><Download /></el-icon>
              导出选中为 CSV
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
      <el-button size="small" @click="clearSelection">取消选择</el-button>
    </div>

    <!-- 任务列表 -->
    <el-table
      ref="tableRef"
      :data="issues"
      v-loading="loading"
      style="width: 100%"
      empty-text="暂无数据"
      @row-contextmenu="handleContextMenu"
      @current-change="handleRowSelect"
      @selection-change="handleSelectionChange"
      highlight-current-row
    >
      <el-table-column type="selection" width="45" />

      <el-table-column label="Key" width="140" resizable>
        <template #default="{ row }">
          <el-link type="primary" :underline="false" @click.stop="openIssue(row)">
            {{ row.key }}
          </el-link>
        </template>
      </el-table-column>

      <el-table-column label="类型" width="140" resizable v-if="visibleColumns.includes('type')">
        <template #default="{ row }">
          <el-tag size="small" :type="getIssueTypeTag(row.fields?.issuetype?.name)">
            {{ row.fields?.issuetype?.name || '-' }}
          </el-tag>
        </template>
      </el-table-column>

      <el-table-column label="摘要" min-width="200" show-overflow-tooltip resizable v-if="visibleColumns.includes('summary')">
        <template #default="{ row }">
          {{ row.fields?.summary || '-' }}
        </template>
      </el-table-column>

      <el-table-column label="状态" width="130" resizable v-if="visibleColumns.includes('status')">
        <template #default="{ row }">
          <el-tag
            size="small"
            :type="getStatusTag(row.fields?.status?.name)"
            effect="plain"
          >
            {{ row.fields?.status?.name || '-' }}
          </el-tag>
        </template>
      </el-table-column>

      <el-table-column label="优先级" width="100" resizable :sort-method="sortByPriority" v-if="visibleColumns.includes('priority')">
        <template #default="{ row }">
          <span v-if="row.fields?.priority" class="priority-cell">
            {{ row.fields.priority.name || '-' }}
          </span>
          <span v-else>-</span>
        </template>
      </el-table-column>

      <el-table-column label="经办人" width="130" show-overflow-tooltip resizable v-if="visibleColumns.includes('assignee')">
        <template #default="{ row }">
          {{ row.fields?.assignee?.displayName || row.fields?.assignee?.name || '未分配' }}
        </template>
      </el-table-column>

      <el-table-column label="更新时间" width="160" resizable sortable :sort-method="sortByUpdated" v-if="visibleColumns.includes('updated')">
        <template #default="{ row }">
          {{ formatDate(row.fields?.updated) }}
        </template>
      </el-table-column>

      <el-table-column label="创建时间" width="160" resizable sortable :sort-method="sortByCreated" v-if="visibleColumns.includes('created')">
        <template #default="{ row }">
          {{ formatDate(row.fields?.created) }}
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-wrapper" v-if="pagination.total > 0">
      <el-pagination
        v-model:current-page="pagination.currentPage"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="handlePageChange"
        @size-change="handleSizeChange"
      />
    </div>

    <!-- 右键菜单 -->
    <teleport to="body">
      <div
        v-if="contextMenu.visible"
        class="context-menu"
        :style="{ left: contextMenu.x + 'px', top: contextMenu.y + 'px' }"
      >
        <div class="context-menu-title">
          <el-tag size="small" :type="getStatusTag(contextMenu.issue?.fields?.status?.name)">
            {{ contextMenu.issue?.fields?.status?.name || '-' }}
          </el-tag>
          <span class="context-menu-key">{{ contextMenu.issue?.key }}</span>
        </div>
        <div class="context-menu-divider"></div>

        <!-- 状态变更 -->
        <div class="context-menu-group">
          <div class="context-menu-group-title">状态变更</div>
          <template v-if="contextMenu.transitions.length > 0">
            <div
              v-for="t in contextMenu.transitions"
              :key="t.id"
              class="context-menu-item"
              @click="doTransition(t)"
            >
              <el-icon><Right /></el-icon>
              <span>{{ t.name }}</span>
            </div>
          </template>
          <div v-else class="context-menu-item disabled">
            <span>加载中...</span>
          </div>
        </div>

        <div class="context-menu-divider"></div>

        <!-- 操作 -->
        <div class="context-menu-group">
          <div class="context-menu-group-title">操作</div>
          <div class="context-menu-item" @click="createAiPipeline">
            <el-icon><Connection /></el-icon>
            <span>创建 AI 流水线</span>
          </div>
          <div class="context-menu-item" @click="linkLocalProject">
            <el-icon><FolderOpened /></el-icon>
            <span>关联本地项目</span>
          </div>
          <div class="context-menu-item" @click="openInJira">
            <el-icon><Link /></el-icon>
            <span>在 Jira 中打开</span>
          </div>
          <div class="context-menu-item" @click="copyJiraUrl">
            <el-icon><CopyDocument /></el-icon>
            <span>复制 Jira 地址</span>
          </div>
          <div class="context-menu-item" @click="copyIssueKey">
            <el-icon><DocumentCopy /></el-icon>
            <span>复制 Key</span>
          </div>
        </div>
      </div>
    </teleport>

    <!-- 创建 AI 流水线对话框 -->
    <el-dialog
      v-model="pipelineDialogVisible"
      title="创建 AI 流水线"
      width="520px"
    >
      <el-form :model="pipelineForm" label-width="100px">
        <el-form-item label="Jira Issue">
          <el-tag size="small">{{ pipelineForm.issueKey }}</el-tag>
          <span style="margin-left: 8px; color: var(--text-secondary); font-size: 13px">
            {{ pipelineForm.summary }}
          </span>
        </el-form-item>
        <el-form-item label="流水线名称">
          <el-input v-model="pipelineForm.name" placeholder="请输入流水线名称" />
        </el-form-item>
        <el-form-item label="流水线类型">
          <el-select v-model="pipelineForm.type" placeholder="选择类型" style="width: 100%">
            <el-option label="Bug 修复" value="bugfix" />
            <el-option label="功能开发" value="feature" />
            <el-option label="代码审查" value="review" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="pipelineForm.description"
            type="textarea"
            :rows="3"
            placeholder="流水线描述（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pipelineDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitPipeline">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { Refresh, Right, Connection, Link, CopyDocument, ArrowDown, Download, Setting, FolderOpened, DocumentCopy } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { jiraApi, type JiraIssue, type JiraQuery } from '../../api/jira'

const loading = ref(false)
const configured = ref(false)
const issues = ref<JiraIssue[]>([])
const queries = ref<JiraQuery[]>([])
const activeQuery = ref('')
const customJql = ref('')
const tableRef = ref()

// 分页状态
const pagination = ref({
  currentPage: 1,
  pageSize: 20,
  total: 0,
  totalPages: 0,
})

// 筛选状态
const filters = ref({
  status: [] as string[],
  type: [] as string[],
  priority: [] as string[],
  project: [] as string[],
  assignee: [] as string[],
  timeRange: '',
})

// 当前登录用户名
const currentUsername = ref('')

// 从 issues 中提取的可用筛选项
const availableProjects = ref<string[]>([])
const availableAssignees = ref<string[]>([])

const hasActiveFilters = computed(() => {
  return filters.value.status.length > 0 ||
    filters.value.type.length > 0 ||
    filters.value.priority.length > 0 ||
    filters.value.project.length > 0 ||
    filters.value.assignee.length > 0 ||
    filters.value.timeRange !== ''
})

// 右键菜单状态
const contextMenu = ref({
  visible: false,
  x: 0,
  y: 0,
  issue: null as JiraIssue | null,
  transitions: [] as { id: string; name: string }[],
})

// 批量选择状态
const selectedRows = ref<JiraIssue[]>([])
const availableBatchTransitions = [
  { id: '31', name: '开发中' },
  { id: '41', name: '开发完成' },
  { id: '51', name: '联调中' },
  { id: '61', name: '关闭' },
  { id: '71', name: '暂缓' },
]

// 列显示控制
const allColumns = [
  { key: 'type', label: '类型' },
  { key: 'summary', label: '摘要' },
  { key: 'status', label: '状态' },
  { key: 'priority', label: '优先级' },
  { key: 'assignee', label: '经办人' },
  { key: 'updated', label: '更新时间' },
  { key: 'created', label: '创建时间' },
]
const visibleColumns = ref<string[]>(allColumns.map(c => c.key))
const COLUMN_SETTINGS_KEY = 'jira-board-columns'

const loadColumnSettings = () => {
  try {
    const saved = localStorage.getItem(COLUMN_SETTINGS_KEY)
    if (saved) {
      visibleColumns.value = JSON.parse(saved)
    }
  } catch {
    // ignore
  }
}

const saveColumnSettings = () => {
  localStorage.setItem(COLUMN_SETTINGS_KEY, JSON.stringify(visibleColumns.value))
}

// AI 流水线对话框
const pipelineDialogVisible = ref(false)
const pipelineForm = ref({
  issueKey: '',
  summary: '',
  name: '',
  type: 'bugfix',
  description: '',
})

const loadQueries = async () => {
  try {
    const { data } = await jiraApi.getQueries()
    let queryList = data.queries || []

    // 检查 sprint 查询是否有结果，没有则隐藏
    const sprintQuery = queryList.find(q => q.name === 'sprint_issues')
    if (sprintQuery) {
      try {
        const { data: sprintData } = await jiraApi.getIssues({
          jql: sprintQuery.jql,
          page: 1,
          page_size: 1
        })
        if (!sprintData.total || sprintData.total === 0) {
          queryList = queryList.filter(q => q.name !== 'sprint_issues')
        }
      } catch {
        queryList = queryList.filter(q => q.name !== 'sprint_issues')
      }
    }

    queries.value = queryList
  } catch {
    // queries load failed, use defaults
  }
}

const checkConfig = async () => {
  try {
    const { data } = await jiraApi.getConfig()
    configured.value = data.configured || false
    if (data.configured && data.username) {
      currentUsername.value = data.username
    }
  } catch {
    configured.value = false
  }
}

const loadIssues = async (params?: { jql?: string; query_name?: string; page?: number }) => {
  if (!configured.value) return

  loading.value = true

  let requestParams: { jql?: string; query_name?: string; page: number; page_size: number }

  if (params && (params.jql || params.query_name)) {
    requestParams = {
      ...params,
      page: params.page || pagination.value.currentPage,
      page_size: pagination.value.pageSize,
    }
  } else if (activeQuery.value) {
    requestParams = {
      query_name: activeQuery.value,
      page: pagination.value.currentPage,
      page_size: pagination.value.pageSize,
    }
  } else if (customJql.value) {
    requestParams = {
      jql: customJql.value,
      page: pagination.value.currentPage,
      page_size: pagination.value.pageSize,
    }
  } else {
    const jql = buildJqlFromFilters()
    if (jql) {
      requestParams = {
        jql,
        page: pagination.value.currentPage,
        page_size: pagination.value.pageSize,
      }
    } else if (queries.value.length > 0) {
      requestParams = {
        query_name: queries.value[0].name,
        page: pagination.value.currentPage,
        page_size: pagination.value.pageSize,
      }
    } else {
      requestParams = {
        query_name: 'my_assigned_issues',
        page: pagination.value.currentPage,
        page_size: pagination.value.pageSize,
      }
    }
  }

  try {
    const { data } = await jiraApi.getIssues(requestParams)
    issues.value = data.issues || []
    pagination.value.total = data.total || 0
    pagination.value.totalPages = data.total_pages || 0
    pagination.value.currentPage = data.page || 1
    // 从返回数据中提取可用的筛选选项
    extractFilterOptions(issues.value)
  } catch (err: any) {
    const msg = err?.response?.data?.detail || '获取 Jira issues 失败'
    ElMessage.error(msg)
    issues.value = []
  } finally {
    loading.value = false
  }
}

const switchQuery = (name: string) => {
  const query = queries.value.find(q => q.name === name)
  if (!query) return

  activeQuery.value = name
  customJql.value = ''
  // 重置分页
  pagination.value.currentPage = 1

  // 直接使用 query_name 查询（后端会解析 JQL 并替换 currentUser）
  loadIssues({ query_name: name })
}

// 解析 JQL 并映射为筛选条件
const parseJqlToFilters = (jql: string) => {
  // 重置筛选条件
  filters.value = {
    status: [],
    type: [],
    priority: [],
    project: [],
    assignee: [],
    timeRange: '',
  }

  // 解析经办人
  if (jql.includes('assignee = currentUser()') && currentUsername.value) {
    filters.value.assignee = [currentUsername.value]
  }

  // 解析状态
  const statusMatch = jql.match(/status\s+(?:in\s*\(([^)]+)\)|=\s*"([^"]+)")/i)
  if (statusMatch) {
    const statusStr = statusMatch[1] || statusMatch[2]
    if (statusStr && !statusStr.includes('currentUser()')) {
      const statuses = statusStr.match(/"([^"]+)"/g)?.map(s => s.replace(/"/g, '')) || []
      filters.value.status = statuses.filter(s => s !== '关闭')
    }
  }

  // 解析类型
  const typeMatch = jql.match(/issuetype\s+(?:in\s*\(([^)]+)\)|=\s*"([^"]+)")/i)
  if (typeMatch) {
    const typeStr = typeMatch[1] || typeMatch[2]
    if (typeStr) {
      const types = typeStr.match(/"([^"]+)"/g)?.map(s => s.replace(/"/g, '')) || []
      filters.value.type = types
    }
  }

  // 解析优先级
  const priorityMatch = jql.match(/priority\s+(?:in\s*\(([^)]+)\)|=\s*"([^"]+)")/i)
  if (priorityMatch) {
    const priorityStr = priorityMatch[1] || priorityMatch[2]
    if (priorityStr) {
      const priorities = priorityStr.match(/"([^"]+)"/g)?.map(s => s.replace(/"/g, '')) || []
      filters.value.priority = priorities
    }
  }

  // 解析时间范围
  if (jql.includes('updated >= -7d')) {
    filters.value.timeRange = '7days'
  } else if (jql.includes('updated >= -3d')) {
    filters.value.timeRange = '3days'
  } else if (jql.includes('updated >= -30d')) {
    filters.value.timeRange = '30days'
  } else if (jql.includes('updated >= -1d')) {
    filters.value.timeRange = 'today'
  }
}

const executeCustomJql = () => {
  if (!customJql.value.trim()) {
    ElMessage.warning('请输入 JQL 查询')
    return
  }
  activeQuery.value = ''
  // 重置分页
  pagination.value.currentPage = 1
  loadIssues({ jql: customJql.value.trim() })
}

const handleRowSelect = (currentRow: JiraIssue | null, oldRow: JiraIssue | null) => {
  // 行选中时仅更新状态，不执行任何跳转
  if (currentRow) {
    tableRef.value?.setCurrentRow(currentRow)
  }
}

// 批量选择处理
const handleSelectionChange = (rows: JiraIssue[]) => {
  selectedRows.value = rows
}

const clearSelection = () => {
  tableRef.value?.clearSelection()
  selectedRows.value = []
}

// 批量操作处理
const handleBatchAction = async (command: string) => {
  if (command === 'export') {
    exportToCsv(selectedRows.value)
    return
  }

  const transition = availableBatchTransitions.find(t => t.id === command)
  if (!transition) return

  const confirmMsg = `确认将 ${selectedRows.value.length} 个 Issue 变更为「${transition.name}」？`
  if (!confirm(confirmMsg)) return

  try {
    // 串行执行批量变更（避免 Jira 限流）
    let successCount = 0
    let failCount = 0
    for (const issue of selectedRows.value) {
      try {
        await jiraApi.doTransition(issue.key, command)
        successCount++
      } catch {
        failCount++
      }
      // 100ms 间隔避免限流
      await new Promise(resolve => setTimeout(resolve, 100))
    }

    if (successCount > 0) {
      ElMessage.success(`成功变更 ${successCount} 个 Issue`)
    }
    if (failCount > 0) {
      ElMessage.warning(`${failCount} 个 Issue 变更失败`)
    }

    clearSelection()
    await loadIssues(activeQuery.value ? { query_name: activeQuery.value } : undefined)
  } catch (err: any) {
    ElMessage.error('批量操作失败')
  }
}

// CSV 导出
const exportToCsv = (data: JiraIssue[]) => {
  const headers = ['Key', '类型', '摘要', '状态', '优先级', '经办人', '更新时间', '创建时间']
  const rows = data.map(issue => [
    issue.key,
    issue.fields?.issuetype?.name || '',
    issue.fields?.summary || '',
    issue.fields?.status?.name || '',
    issue.fields?.priority?.name || '',
    issue.fields?.assignee?.displayName || issue.fields?.assignee?.name || '未分配',
    formatDate(issue.fields?.updated),
    formatDate(issue.fields?.created),
  ])

  const csvContent = [
    headers.join(','),
    ...rows.map(row => row.map(cell => `"${(cell || '').replace(/"/g, '""')}"`).join(','))
  ].join('\n')

  const blob = new Blob(['\uFEFF' + csvContent], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `jira-issues-${new Date().toISOString().split('T')[0]}.csv`
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

// 从 issue 数据中提取可用的项目和经办人列表
const extractFilterOptions = (issueList: JiraIssue[]) => {
  const projects = new Set<string>()
  const assignees = new Set<string>()

  for (const issue of issueList) {
    const projectKey = (issue as any).self?.split('/').find((s: string) => /^[A-Z]+$/.test(s))
    if (projectKey) projects.add(projectKey)

    const assignee = issue.fields?.assignee?.displayName || issue.fields?.assignee?.name
    if (assignee) assignees.add(assignee)
  }

  availableProjects.value = Array.from(projects).sort()
  availableAssignees.value = Array.from(assignees).sort()
}

// 根据筛选条件拼接 JQL
const buildJqlFromFilters = (): string => {
  const conditions: string[] = []

  if (filters.value.status.length > 0) {
    const statusList = filters.value.status.map(s => `"${s}"`).join(',')
    conditions.push(`status in (${statusList})`)
  }

  if (filters.value.type.length > 0) {
    const typeList = filters.value.type.map(t => `"${t}"`).join(',')
    conditions.push(`issuetype in (${typeList})`)
  }

  if (filters.value.priority.length > 0) {
    const priorityList = filters.value.priority.map(p => `"${p}"`).join(',')
    conditions.push(`priority in (${priorityList})`)
  }

  if (filters.value.project.length > 0) {
    const projectList = filters.value.project.join(',')
    conditions.push(`project in (${projectList})`)
  }

  if (filters.value.assignee.length > 0) {
    const assigneeList = filters.value.assignee.map(a => `"${a}"`).join(',')
    conditions.push(`assignee in (${assigneeList})`)
  }

  if (filters.value.timeRange) {
    const now = new Date()
    let startDate: Date
    switch (filters.value.timeRange) {
      case 'today':
        startDate = new Date(now.getFullYear(), now.getMonth(), now.getDate())
        break
      case '3days':
        startDate = new Date(now.getTime() - 3 * 24 * 60 * 60 * 1000)
        break
      case '7days':
        startDate = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
        break
      case '30days':
        startDate = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000)
        break
      default:
        startDate = new Date(0)
    }
    const dateStr = startDate.toISOString().split('T')[0]
    conditions.push(`updated >= "${dateStr}"`)
  }

  return conditions.join(' AND ')
}

// 应用筛选
const applyFilters = () => {
  if (loading.value) return // 防止加载中重复调用

  const jql = buildJqlFromFilters()
  activeQuery.value = ''
  customJql.value = ''
  saveFiltersToStorage()
  // 重置分页
  pagination.value.currentPage = 1

  if (jql) {
    loadIssues({ jql })
  } else {
    // 没有筛选条件，加载默认查询
    if (queries.value.length > 0) {
      activeQuery.value = queries.value[0].name
      loadIssues({ query_name: queries.value[0].name })
    }
  }
}

// 清除筛选
const clearFilters = () => {
  filters.value = {
    status: [],
    type: [],
    priority: [],
    project: [],
    assignee: [],
    timeRange: '',
  }
  applyFilters()
}

// 分页处理
const handlePageChange = (page: number) => {
  pagination.value.currentPage = page
  const params: { jql?: string; query_name?: string; page: number } = { page }

  if (activeQuery.value) {
    params.query_name = activeQuery.value
  } else if (customJql.value) {
    params.jql = customJql.value
  } else {
    const jql = buildJqlFromFilters()
    if (jql) params.jql = jql
    else params.query_name = queries.value[0]?.name || 'my_assigned_issues'
  }

  loadIssues(params)
}

const handleSizeChange = (size: number) => {
  pagination.value.pageSize = size
  pagination.value.currentPage = 1
  handlePageChange(1)
}

// 筛选条件持久化
const FILTERS_STORAGE_KEY = 'jira-board-filters'

const saveFiltersToStorage = () => {
  localStorage.setItem(FILTERS_STORAGE_KEY, JSON.stringify(filters.value))
}

const loadFiltersFromStorage = () => {
  try {
    const saved = localStorage.getItem(FILTERS_STORAGE_KEY)
    if (saved) {
      filters.value = JSON.parse(saved)
    }
  } catch {
    // ignore
  }
}

const openIssue = (row: JiraIssue) => {
  // 从已有的 Jira URL 中提取 base URL（通过 issue self 链接）
  const selfUrl = (row as any).self
  if (selfUrl) {
    const baseUrl = selfUrl.replace(/\/rest\/api\/.*$/, '')
    window.open(`${baseUrl}/browse/${row.key}`, '_blank')
  }
}

// 右键菜单
const handleContextMenu = (row: JiraIssue, _column: any, event: MouseEvent) => {
  event.preventDefault()
  contextMenu.value.issue = row
  contextMenu.value.transitions = []

  // 调整菜单位置，防止超出视口
  const x = Math.min(event.clientX, window.innerWidth - 220)
  const y = Math.min(event.clientY, window.innerHeight - 300)
  contextMenu.value.x = x
  contextMenu.value.y = y
  contextMenu.value.visible = true

  // 加载可用的状态变更
  loadTransitions(row.key)
}

const loadTransitions = async (issueKey: string) => {
  try {
    const { data } = await jiraApi.getTransitions(issueKey)
    // 过滤掉"开发完成"状态
    const transitions = (data.transitions || []).filter(
      (t: { name: string }) => t.name !== '开发完成'
    )
    contextMenu.value.transitions = transitions
  } catch {
    contextMenu.value.transitions = []
  }
}

const closeContextMenu = () => {
  contextMenu.value.visible = false
}

const doTransition = async (transition: { id: string; name: string }) => {
  const issue = contextMenu.value.issue
  if (!issue) return
  closeContextMenu()

  try {
    await jiraApi.doTransition(issue.key, transition.id)
    ElMessage.success(`已将 ${issue.key} 变更为「${transition.name}」`)
    // 刷新列表
    await loadIssues(activeQuery.value ? { query_name: activeQuery.value } : undefined)
  } catch (err: any) {
    const msg = err?.response?.data?.detail || '状态变更失败'
    ElMessage.error(msg)
  }
}

const createAiPipeline = () => {
  const issue = contextMenu.value.issue
  if (!issue) return
  closeContextMenu()

  pipelineForm.value = {
    issueKey: issue.key,
    summary: issue.fields?.summary || '',
    name: `[${issue.key}] ${issue.fields?.summary || ''}`,
    type: 'bugfix',
    description: `基于 Jira Issue ${issue.key} 创建的 AI 流水线\n摘要: ${issue.fields?.summary || ''}`,
  }

  // 根据 issue 类型自动选择流水线类型
  const typeName = issue.fields?.issuetype?.name || ''
  if (typeName.includes('Bug') || typeName.includes('BUG')) {
    pipelineForm.value.type = 'bugfix'
  } else if (typeName.includes('需求') || typeName.includes('Story')) {
    pipelineForm.value.type = 'feature'
  } else {
    pipelineForm.value.type = 'custom'
  }

  pipelineDialogVisible.value = true
}

const submitPipeline = () => {
  // TODO: 调用创建 AI 流水线的 API
  ElMessage.success(`流水线「${pipelineForm.value.name}」创建成功`)
  pipelineDialogVisible.value = false
}

const openInJira = () => {
  const issue = contextMenu.value.issue
  if (!issue) return
  closeContextMenu()

  const selfUrl = (issue as any).self
  if (selfUrl) {
    const baseUrl = selfUrl.replace(/\/rest\/api\/.*$/, '')
    window.open(`${baseUrl}/browse/${issue.key}`, '_blank')
  }
}

const copyIssueKey = () => {
  const issue = contextMenu.value.issue
  if (!issue) return
  closeContextMenu()

  navigator.clipboard.writeText(issue.key)
  ElMessage.success(`已复制 ${issue.key}`)
}

const copyJiraUrl = () => {
  const issue = contextMenu.value.issue
  if (!issue) return
  closeContextMenu()

  const selfUrl = (issue as any).self
  if (selfUrl) {
    const baseUrl = selfUrl.replace(/\/rest\/api\/.*$/, '')
    const url = `${baseUrl}/browse/${issue.key}`
    navigator.clipboard.writeText(url)
    ElMessage.success('已复制 Jira 地址')
  }
}

const linkLocalProject = () => {
  closeContextMenu()
  ElMessage.info('功能开发中...')
}

const getIssueTypeTag = (type?: string): '' | 'success' | 'warning' | 'danger' | 'info' => {
  if (!type) return ''
  const map: Record<string, '' | 'success' | 'warning' | 'danger' | 'info'> = {
    'Bug': 'danger',
    'BUG及数据问题': 'danger',
    'Story': 'success',
    '需求': 'success',
    'Task': '',
    '编码任务': '',
    'Epic': 'warning',
    'Sub-task': 'info',
  }
  return map[type] || ''
}

const getStatusTag = (status?: string): '' | 'success' | 'warning' | 'danger' | 'info' => {
  if (!status) return ''
  if (status === '关闭' || status === 'Done' || status === 'Closed') return 'success'
  if (status === '开发中' || status === '开发完成' || status === '联调中' || status === 'review') return ''
  if (status === '新增' || status === '待办' || status === 'Open' || status === 'To Do') return 'info'
  if (status === '暂缓') return 'warning'
  return 'warning'
}

const formatDate = (dateStr?: string) => {
  if (!dateStr) return '-'
  try {
    const d = new Date(dateStr)
    return d.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return dateStr
  }
}

// 优先级排序函数（紧急 > 高 > 中 > 低）
const priorityOrder: Record<string, number> = {
  '紧急': 1,
  'Highest': 1,
  '高': 2,
  'High': 2,
  '中': 3,
  'Medium': 3,
  '低': 4,
  'Low': 4,
  'Lowest': 5,
}

const sortByPriority = (a: JiraIssue, b: JiraIssue) => {
  const pa = priorityOrder[a.fields?.priority?.name || ''] || 99
  const pb = priorityOrder[b.fields?.priority?.name || ''] || 99
  return pa - pb
}

const sortByUpdated = (a: JiraIssue, b: JiraIssue) => {
  const da = new Date(a.fields?.updated || 0).getTime()
  const db = new Date(b.fields?.updated || 0).getTime()
  return da - db
}

const sortByCreated = (a: JiraIssue, b: JiraIssue) => {
  const da = new Date(a.fields?.created || 0).getTime()
  const db = new Date(b.fields?.created || 0).getTime()
  return da - db
}

// 点击其他区域关闭菜单
const handleClickOutside = (e: MouseEvent) => {
  const menu = document.querySelector('.context-menu')
  if (menu && !menu.contains(e.target as Node)) {
    closeContextMenu()
  }
}

// 按 ESC 关闭菜单
const handleKeyDown = (e: KeyboardEvent) => {
  if (e.key === 'Escape') {
    closeContextMenu()
  }
}

onMounted(async () => {
  document.addEventListener('click', handleClickOutside)
  document.addEventListener('keydown', handleKeyDown)

  // 加载筛选条件和列设置
  loadFiltersFromStorage()
  loadColumnSettings()

  await checkConfig()
  await loadQueries()
  if (configured.value) {
    // 如果有保存的筛选条件，应用筛选
    if (hasActiveFilters.value) {
      applyFilters()
    } else if (queries.value.length > 0) {
      activeQuery.value = queries.value[0].name
      await loadIssues({ query_name: queries.value[0].name })
    }
  }
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  document.removeEventListener('keydown', handleKeyDown)
})
</script>

<style scoped>
.jira-board {
  padding: 24px;
  height: 100%;
  box-sizing: border-box;
  overflow-y: auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.issue-count {
  font-size: 13px;
  color: var(--text-muted);
}

.query-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.jql-bar {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
}

.jql-bar .el-input {
  flex: 1;
}

/* 筛选工具栏 */
.filter-toolbar {
  margin-bottom: 16px;
  padding: 12px 16px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
}

.filter-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
}

/* 批量操作工具栏 */
.batch-toolbar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  padding: 10px 16px;
  background: rgba(88, 166, 255, 0.1);
  border: 1px solid var(--accent-primary, #58a6ff);
  border-radius: 8px;
}

.batch-count {
  font-size: 14px;
  color: var(--accent-primary, #58a6ff);
  font-weight: 500;
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
  padding: 8px 0;
}

:deep(.el-pagination) {
  --el-pagination-bg-color: var(--bg-secondary);
  --el-pagination-text-color: var(--text-secondary);
  --el-pagination-button-bg-color: var(--bg-secondary);
  --el-pagination-hover-color: var(--accent-primary);
}

:deep(.el-pagination .el-pager li) {
  background-color: var(--bg-secondary);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
}

:deep(.el-pagination .el-pager li.is-active) {
  background-color: var(--accent-primary);
  color: #fff;
}

:deep(.el-pagination .el-pager li:hover) {
  color: var(--accent-primary);
}

:deep(.el-pagination button) {
  background-color: var(--bg-secondary) !important;
  color: var(--text-secondary) !important;
}

:deep(.el-pagination button:hover) {
  color: var(--accent-primary) !important;
}

:deep(.el-pagination .el-select .el-input__wrapper) {
  background-color: var(--bg-secondary);
}

:deep(.el-pagination .el-input__inner) {
  color: var(--text-secondary);
}

:deep(.el-pagination__total) {
  color: var(--text-secondary);
}

/* 列设置 */
.column-settings {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.column-settings .el-checkbox {
  display: flex;
  width: 100%;
}

.priority-cell {
  font-size: 13px;
}

/* Loading 遮罩暗黑适配 */
:deep(.el-loading-mask) {
  background-color: rgba(0, 0, 0, 0.7);
}

:deep(.el-loading-spinner .circular .path) {
  stroke: var(--accent-primary);
}

/* 表格样式 */
:deep(.el-table__row) {
  cursor: pointer;
}

:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-table__empty-text) {
  padding: 40px 0;
  font-size: 14px;
}

:deep(.el-table .el-table__cell) {
  padding: 8px 0;
}

/* 让列拖拽手柄可见 */
:deep(.el-table__column-resize-proxy) {
  background: var(--accent-primary) !important;
}

:deep(th.el-table__cell.is-sortable .el-table__column-resize-trigger) {
  opacity: 0.3;
}

:deep(th.el-table__cell:hover .el-table__column-resize-trigger) {
  opacity: 1;
}

/* 暗黑模式行选中高亮 */
:deep(.el-table) {
  --el-table-current-row-bg-color: rgba(88, 166, 255, 0.12);
  --el-table-row-hover-bg-color: rgba(88, 166, 255, 0.08);
}

:deep(.el-table__row.current-row > td) {
  --el-table-current-row-bg-color: rgba(88, 166, 255, 0.12);
}

:deep(.el-table__row.current-row > td.el-table__cell:first-child) {
  border-left: 3px solid var(--accent-primary, #58a6ff) !important;
  padding-left: 5px;
}
</style>

<!-- 右键菜单全局样式 -->
<style>
.context-menu {
  position: fixed;
  z-index: 9999;
  min-width: 200px;
  background: var(--bg-secondary, #161b22);
  border: 1px solid var(--border-color, #30363d);
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  padding: 6px 0;
  user-select: none;
  animation: contextMenuFadeIn 0.12s ease;
}

@keyframes contextMenuFadeIn {
  from {
    opacity: 0;
    transform: scale(0.95);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.context-menu-title {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  font-size: 12px;
}

.context-menu-key {
  color: var(--text-secondary, #8b949e);
  font-family: monospace;
}

.context-menu-divider {
  height: 1px;
  background: var(--border-color, #30363d);
  margin: 4px 0;
}

.context-menu-group-title {
  padding: 6px 14px 4px;
  font-size: 11px;
  color: var(--text-muted, #6e7681);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.context-menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 14px;
  font-size: 13px;
  color: var(--text-primary, #e6edf3);
  cursor: pointer;
  transition: background 0.15s;
}

.context-menu-item:hover {
  background: var(--bg-tertiary, #21262d);
}

.context-menu-item .el-icon {
  font-size: 14px;
  color: var(--text-muted, #6e7681);
  width: 16px;
  text-align: center;
}

.context-menu-item.disabled {
  color: var(--text-muted, #6e7681);
  cursor: default;
}

.context-menu-item.disabled:hover {
  background: transparent;
}
</style>
