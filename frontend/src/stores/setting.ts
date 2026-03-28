import { defineStore } from 'pinia'
import api from '../api'
import { ElMessage } from 'element-plus'

interface AIConfig {
  provider: string;
  api_key: string;
  base_url: string;
  model_name: string;
  temperature: number;
  max_tokens: number;
}

export const useSettingStore = defineStore('setting', {
  state: () => ({
    config: {
      provider: 'openai',
      api_key: '',
      base_url: '',
      model_name: 'gpt-3.5-turbo',
      temperature: 0.7,
      max_tokens: 2000,
    } as AIConfig,
    configSaved: false,
    loading: false,
    testing: false,
  }),

  actions: {
    async fetchConfig() {
      this.loading = true
      try {
        const { data } = await api.get('/settings/model')
        if (data && Object.keys(data).length > 0) {
          this.config = { ...this.config, ...data }
          this.configSaved = !!data.api_key
        }
      } catch (err) {
        console.error('获取配置失败', err)
      } finally {
        this.loading = false
      }
    },

    async saveConfig(config: AIConfig) {
      this.loading = true
      try {
        await api.post('/settings/model', config)
        this.config = { ...config }
        this.configSaved = true
        ElMessage.success('配置已保存')
      } catch (err) {
        ElMessage.error('保存失败')
        throw err
      } finally {
        this.loading = false
      }
    },

    async testConnection(config: AIConfig) {
      this.testing = true
      try {
        const { data } = await api.post('/settings/model/test', { config })
        if (data.success) {
          ElMessage.success(`连接成功！模型响应: ${data.result}`)
          return true
        } else {
          ElMessage.error(`连接失败: ${data.message}`)
          return false
        }
      } catch (err: any) {
        const msg = err.response?.data?.detail || '连接失败'
        ElMessage.error(msg)
        return false
      } finally {
        this.testing = false
      }
    }
  }
})
