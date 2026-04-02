import { defineStore } from 'pinia'
import api from '../api'
import { ElMessage } from 'element-plus'

interface Report {
  id: number;
  project_id: number;
  project_name: string;
  template_id: number;
  type: 'daily' | 'weekly' | 'monthly';
  content: string;
  detail?: string;
  start_date?: string;
  end_date?: string;
  total_hours?: number;
  a8_submitted?: boolean;
  created_at: string;
  updated_at: string;
  metadata?: any;
}

interface GenerateParams {
  project_ids: number[];
  template_id: number | null;
  type: string;
  start_date: string;
  end_date: string;
  authors: string[];
}

export const useReportStore = defineStore('report', {
  state: () => ({
    reports: [] as Report[],
    currentReport: null as Report | null,
    loading: false,
    generating: false,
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
    async fetchReports(params: any = {}) {
      this.loading = true
      try {
        const { data } = await api.get('/reports', { params })
        this.reports = data
      } catch (err) {
        ElMessage.error('获取报告列表失败')
        console.error(err)
      } finally {
        this.loading = false
      }
    },

    async generateReport(params: GenerateParams) {
      this.generating = true
      try {
        const { data } = await api.post('/reports/generate', params)
        ElMessage.success('报告生成成功')
        await this.fetchReports()
        return data
      } catch (err: any) {
        const errorMsg = err.response?.data?.detail || '报告生成失败'
        ElMessage.error(errorMsg)
        throw err
      } finally {
        this.generating = false
      }
    },

    async fetchReportDetail(id: number) {
      try {
        const { data } = await api.get(`/reports/${id}`)
        return data
      } catch (err) {
        ElMessage.error('获取报告详情失败')
        throw err
      }
    },

    async updateReportContent(id: number, content: string) {
      try {
        await api.put(`/reports/${id}`, { content })
        if (this.currentReport && this.currentReport.id === id) {
          this.currentReport.content = content
        }
        // 更新列表中的内容
        const index = this.reports.findIndex(r => r.id === id)
        if (index !== -1) {
          this.reports[index].content = content
        }
      } catch (err) {
        ElMessage.error('更新报告失败')
        throw err
      }
    },

    async deleteReport(id: number) {
      try {
        await api.delete(`/reports/${id}`)
        ElMessage.success('删除成功')
        this.reports = this.reports.filter(r => r.id !== id)
        if (this.currentReport?.id === id) {
          this.currentReport = null
        }
      } catch (err) {
        ElMessage.error('删除失败')
        throw err
      }
    },

    setCurrentReport(report: Report | null) {
      this.currentReport = report
    }
  }
})
