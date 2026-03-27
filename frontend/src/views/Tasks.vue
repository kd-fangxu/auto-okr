<template>
  <div class="tasks">
    <div class="page-header">
      <h2>定时任务</h2>
      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>
        新建任务
      </el-button>
    </div>

    <el-card>
      <el-table :data="tasks" style="width: 100%">
        <el-table-column prop="name" label="任务名称" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getTypeTag(row.type)">{{ getTypeName(row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="cron_expression" label="Cron 表达式" width="150" />
        <el-table-column prop="template_name" label="模板" width="120" />
        <el-table-column prop="enabled" label="状态" width="100">
          <template #default="{ row }">
            <el-switch
              v-model="row.enabled"
              @change="toggleTask(row)"
            />
          </template>
        </el-table-column>
        <el-table-column prop="last_run" label="上次执行" width="180">
          <template #default="{ row }">
            {{ row.last_run || '未执行' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <button class="action-run-btn" @click="runNow(row)" title="立即执行">
              <el-icon><VideoPlay /></el-icon>
            </button>
            <button class="action-edit-btn" @click="editTask(row)" title="编辑">
              <el-icon><Edit /></el-icon>
            </button>
            <button class="action-delete-btn" @click="deleteTask(row)" title="删除">
              <el-icon><Delete /></el-icon>
            </button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑任务' : '新建任务'"
      width="600px"
    >
      <el-form :model="form" label-width="100px">
        <el-form-item label="任务名称">
          <el-input v-model="form.name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="任务类型">
          <el-select v-model="form.type" placeholder="选择类型" style="width: 100%">
            <el-option label="日报" value="daily" />
            <el-option label="周报" value="weekly" />
            <el-option label="月报" value="monthly" />
          </el-select>
        </el-form-item>
        <el-form-item label="Cron 表达式">
          <el-input v-model="form.cron_expression" placeholder="例如: 0 18 * * *" />
          <div class="cron-help">
            <el-button size="small" @click="setCron('daily')">每日 18:00</el-button>
            <el-button size="small" @click="setCron('weekly')">每周五 18:00</el-button>
            <el-button size="small" @click="setCron('monthly')">每月28日 18:00</el-button>
          </div>
        </el-form-item>
        <el-form-item label="选择项目">
          <el-select
            v-model="form.project_ids"
            multiple
            placeholder="选择项目"
            style="width: 100%"
            collapse-tags
            collapse-tags-tooltip
          >
            <el-option
              v-for="project in projects"
              :key="project.id"
              :label="project.name"
              :value="project.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="提交人">
          <div class="authors-input">
            <el-tag
              v-for="(author, idx) in form.authors"
              :key="idx"
              closable
              @close="removeAuthor(idx)"
              class="author-tag"
            >
              {{ author }}
            </el-tag>
            <el-input
              v-model="newAuthor"
              placeholder="输入后按回车添加"
              size="small"
              style="width: 150px"
              @keyup.enter="addAuthor"
              @blur="addAuthor"
            />
          </div>
          <div class="form-tip">留空则查询所有提交人的记录</div>
        </el-form-item>
        <el-form-item label="选择模板">
          <el-select v-model="form.template_id" placeholder="选择模板" style="width: 100%">
            <el-option
              v-for="template in templates"
              :key="template.id"
              :label="template.name"
              :value="template.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="启用">
          <el-switch v-model="form.enabled" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script lang="ts">
export default {
  name: 'Tasks',
}
</script>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

const tasks = ref([])
const projects = ref([])
const templates = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const newAuthor = ref('')

const form = ref({
  name: '',
  type: 'daily',
  cron_expression: '',
  project_ids: [] as number[],
  authors: [] as string[],
  template_id: null as number | null,
  enabled: true,
})

const addAuthor = () => {
  const author = newAuthor.value.trim()
  if (author && !form.value.authors.includes(author)) {
    form.value.authors.push(author)
  }
  newAuthor.value = ''
}

const removeAuthor = (idx: number) => {
  form.value.authors.splice(idx, 1)
}

const getTypeTag = (type: string) => {
  const map: Record<string, string> = {
    daily: 'success',
    weekly: 'warning',
    monthly: 'danger',
  }
  return map[type] || 'info'
}

const getTypeName = (type: string) => {
  const map: Record<string, string> = {
    daily: '日报',
    weekly: '周报',
    monthly: '月报',
  }
  return map[type] || type
}

const setCron = (type: string) => {
  const cronMap: Record<string, string> = {
    daily: '0 18 * * *',
    weekly: '0 18 * * 5',
    monthly: '0 18 28-31 * *',
  }
  form.value.cron_expression = cronMap[type]
}

const fetchData = async () => {
  try {
    const [tasksRes, projectsRes, templatesRes] = await Promise.all([
      api.get('/scheduled-tasks'),
      api.get('/projects'),
      api.get('/templates'),
    ])
    tasks.value = tasksRes.data
    projects.value = projectsRes.data
    templates.value = templatesRes.data
  } catch (error) {
    ElMessage.error('获取数据失败')
  }
}

const showAddDialog = () => {
  isEdit.value = false
  editId.value = null
  form.value = {
    name: '',
    type: 'daily',
    cron_expression: '',
    project_ids: [],
    authors: [],
    template_id: null,
    enabled: true,
  }
  dialogVisible.value = true
}

const editTask = (row: any) => {
  isEdit.value = true
  editId.value = row.id
  form.value = {
    name: row.name,
    type: row.type,
    cron_expression: row.cron_expression,
    project_ids: row.project_ids || [],
    authors: row.authors || [],
    template_id: row.template_id,
    enabled: row.enabled,
  }
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    if (isEdit.value && editId.value) {
      await api.put(`/scheduled-tasks/${editId.value}`, form.value)
      ElMessage.success('更新成功')
    } else {
      await api.post('/scheduled-tasks', form.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const toggleTask = async (row: any) => {
  try {
    await api.put(`/scheduled-tasks/${row.id}`, { enabled: row.enabled })
    ElMessage.success(row.enabled ? '已启用' : '已禁用')
  } catch (error) {
    ElMessage.error('操作失败')
    row.enabled = !row.enabled
  }
}

const runNow = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要立即执行这个任务吗？', '提示', {
      type: 'warning',
    })
    await api.post(`/scheduled-tasks/${row.id}/run`)
    ElMessage.success('任务已执行')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('执行失败')
    }
  }
}

const deleteTask = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除这个任务吗？', '提示', {
      type: 'warning',
    })
    await api.delete(`/scheduled-tasks/${row.id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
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
}

.cron-help {
  margin-top: 10px;
  display: flex;
  gap: 10px;
}

.action-run-btn,
.action-edit-btn,
.action-delete-btn {
  width: 32px;
  height: 32px;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: transparent;
  color: var(--text-muted);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-left: 8px;
  transition: all 0.2s ease;
}

.action-run-btn:first-child,
.action-edit-btn:first-child {
  margin-left: 0;
}

.action-run-btn:hover {
  background: rgba(63, 185, 80, 0.15);
  border-color: var(--accent-success);
  color: var(--accent-success);
}

.action-edit-btn:hover {
  background: rgba(88, 166, 255, 0.15);
  border-color: var(--accent-primary);
  color: var(--accent-primary);
}

.action-delete-btn:hover {
  background: rgba(248, 81, 73, 0.15);
  border-color: var(--accent-danger);
  color: var(--accent-danger);
}

.action-run-btn:active,
.action-edit-btn:active,
.action-delete-btn:active {
  transform: scale(0.95);
}

/* 提交人输入 */
.authors-input {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  padding: 4px 8px;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 4px;
  min-height: 32px;
}

.author-tag {
  background: rgba(88, 166, 255, 0.2) !important;
  color: var(--accent-primary) !important;
  border: none !important;
}

.authors-input .el-input__wrapper {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

.form-tip {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}
</style>