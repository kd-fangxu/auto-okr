import { defineStore } from 'pinia'
import api from '../api'
import { ElMessage } from 'element-plus'

interface Template {
  id: number;
  name: string;
  type: string;
  prompt: string;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

interface TemplateFormData {
  id?: number;
  name: string;
  type: string;
  prompt: string;
  is_default: boolean;
}

export const useTemplateStore = defineStore('template', {
  state: () => ({
    templates: [] as Template[],
    loading: false,
    error: null as string | null,
  }),

  getters: {
    getTypeName: () => (type: string) => {
      const map: Record<string, string> = {
        daily: '日报',
        weekly: '周报',
        monthly: '月报',
        custom: '自定义',
      }
      return map[type] || type
    },
    getTypeTag: () => (type: string) => {
      const map: Record<string, string> = {
        daily: 'success',
        weekly: 'warning',
        monthly: 'danger',
        custom: 'info',
      }
      return map[type] || 'info'
    }
  },

  actions: {
    async fetchTemplates() {
      this.loading = true
      try {
        const { data } = await api.get('/templates')
        this.templates = data
      } catch (err) {
        ElMessage.error('获取模板列表失败')
        console.error(err)
      } finally {
        this.loading = false
      }
    },

    async addTemplate(formData: TemplateFormData) {
      this.loading = true
      try {
        await api.post('/templates', formData)
        ElMessage.success('模板创建成功')
        await this.fetchTemplates()
      } catch (err: any) {
        const errorMsg = err.response?.data?.detail || '模板创建失败'
        ElMessage.error(errorMsg)
        throw err
      } finally {
        this.loading = false
      }
    },

    async updateTemplate(id: number, formData: TemplateFormData) {
      this.loading = true
      try {
        await api.put(`/templates/${id}`, formData)
        ElMessage.success('模板更新成功')
        await this.fetchTemplates()
      } catch (err: any) {
        const errorMsg = err.response?.data?.detail || '模板更新失败'
        ElMessage.error(errorMsg)
        throw err
      } finally {
        this.loading = false
      }
    },

    async deleteTemplate(id: number) {
      try {
        await api.delete(`/templates/${id}`)
        ElMessage.success('删除成功')
        this.templates = this.templates.filter(t => t.id !== id)
      } catch (err) {
        ElMessage.error('删除失败')
        throw err
      }
    }
  }
})
