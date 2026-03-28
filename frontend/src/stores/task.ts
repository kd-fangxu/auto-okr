import { defineStore } from 'pinia'
import api from '../api'
import { ElMessage } from 'element-plus'

interface Task {
  id: number;
  name: string;
  type: 'daily' | 'weekly' | 'monthly';
  cron_expression: string;
  template_id: number;
  template_name?: string;
  project_ids: number[];
  authors: string[];
  enabled: boolean;
  last_run?: string;
  next_run?: string;
  created_at: string;
  updated_at: string;
}

interface TaskFormData {
  id?: number;
  name: string;
  type: string;
  cron_expression: string;
  template_id: number | null;
  project_ids: number[];
  authors: string[];
  enabled: boolean;
}

export const useTaskStore = defineStore('task', {
  state: () => ({
    tasks: [] as Task[],
    loading: false,
    error: null as string | null,
  }),

  getters: {
    getTypeName: () => (type: string) => {
      const map: Record<string, string> = {
        daily: '日报',
        weekly: '周报',
        monthly: '月报',
      }
      return map[type] || type
    },
    getTypeTag: () => (type: string) => {
      const map: Record<string, string> = {
        daily: 'success',
        weekly: 'warning',
        monthly: 'danger',
      }
      return map[type] || 'info'
    }
  },

  actions: {
    async fetchTasks() {
      this.loading = true
      try {
        const { data } = await api.get('/scheduled-tasks')
        this.tasks = data
      } catch (err) {
        ElMessage.error('获取任务列表失败')
        console.error(err)
      } finally {
        this.loading = false
      }
    },

    async addTask(formData: TaskFormData) {
      this.loading = true
      try {
        await api.post('/scheduled-tasks', formData)
        ElMessage.success('任务创建成功')
        await this.fetchTasks()
      } catch (err: any) {
        const errorMsg = err.response?.data?.detail || '任务创建失败'
        ElMessage.error(errorMsg)
        throw err
      } finally {
        this.loading = false
      }
    },

    async updateTask(id: number, formData: TaskFormData) {
      this.loading = true
      try {
        await api.put(`/scheduled-tasks/${id}`, formData)
        ElMessage.success('任务更新成功')
        await this.fetchTasks()
      } catch (err: any) {
        const errorMsg = err.response?.data?.detail || '任务更新失败'
        ElMessage.error(errorMsg)
        throw err
      } finally {
        this.loading = false
      }
    },

    async deleteTask(id: number) {
      try {
        await api.delete(`/scheduled-tasks/${id}`)
        ElMessage.success('删除成功')
        this.tasks = this.tasks.filter(t => t.id !== id)
      } catch (err) {
        ElMessage.error('删除失败')
        throw err
      }
    },

    async toggleTask(task: Task) {
      try {
        await api.put(`/scheduled-tasks/${task.id}`, {
          ...task,
          enabled: task.enabled
        })
        ElMessage.success(task.enabled ? '任务已启用' : '任务已禁用')
      } catch (err) {
        task.enabled = !task.enabled // 恢复原状态
        ElMessage.error('操作失败')
      }
    },

    async runNow(id: number) {
      try {
        await api.post(`/scheduled-tasks/${id}/run`)
        ElMessage.success('任务已开始后台执行')
        await this.fetchTasks()
      } catch (err) {
        ElMessage.error('任务启动失败')
      }
    }
  }
})
