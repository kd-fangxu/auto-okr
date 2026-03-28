import { defineStore } from 'pinia'
import api from '../api'
import { ElMessage } from 'element-plus'

interface Project {
  id: number;
  name: string;
  path: string;
  git_path: string | null;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

interface ProjectFormData {
  id?: number;
  name: string;
  path: string;
  git_path: string | null;
  enabled: boolean;
}

export const useProjectStore = defineStore('project', {
  state: () => ({
    projects: [] as Project[],
    loading: false,
    error: null as string | null,
  }),

  actions: {
    async fetchProjects() {
      this.loading = true
      this.error = null
      try {
        const { data } = await api.get('/projects')
        this.projects = data
      } catch (err: any) {
        this.error = '获取项目列表失败'
        ElMessage.error(this.error)
        console.error(err)
      } finally {
        this.loading = false
      }
    },

    async addProject(formData: ProjectFormData) {
      this.loading = true
      try {
        await api.post('/projects', formData)
        ElMessage.success('添加成功')
        await this.fetchProjects()
      } catch (err: any) {
        const errorMsg = err.response?.data?.detail || '添加失败'
        ElMessage.error(errorMsg)
        throw err
      } finally {
        this.loading = false
      }
    },

    async updateProject(id: number, formData: ProjectFormData) {
      this.loading = true
      try {
        await api.put(`/projects/${id}`, formData)
        ElMessage.success('更新成功')
        await this.fetchProjects()
      } catch (err: any) {
        const errorMsg = err.response?.data?.detail || '更新失败'
        ElMessage.error(errorMsg)
        throw err
      } finally {
        this.loading = false
      }
    },

    async deleteProject(id: number) {
      this.loading = true
      try {
        await api.delete(`/projects/${id}`)
        ElMessage.success('删除成功')
        await this.fetchProjects()
      } catch (err: any) {
        ElMessage.error('删除失败')
        throw err
      } finally {
        this.loading = false
      }
    }
  }
})
