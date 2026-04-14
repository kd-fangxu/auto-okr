import api from "./index"

export interface A8Config {
  url?: string
  username?: string
  password?: string
  auto_approve?: boolean
  auto_ignore_push_warning?: boolean
}

export interface A8Template {
  id: string
  name: string
}

export interface A8PreviewItem {
  activity_date: string
  job_type: string
  cost_time: number
  description: string
}

export interface A8WorkHourItem {
  activity_date: string
  job_type: string
  cost_hours: number
  description: string
  jira_job_code?: string
}

export interface A8SubmitWorkItem {
  activity_date: string
  job_type: string
  cost_time: number
  description: string
  jira_job_code?: string
}

export const a8Api = {
  // 获取配置
  getA8Config() {
    return api.get<{ configured: boolean; data: A8Config | null }>("/a8/config")
  },

  // 保存配置
  saveA8Config(config: A8Config) {
    return api.post("/a8/config", config)
  },

  // 测试连接
  testA8Connection(data: { url: string; username: string; password: string }) {
    return api.post<{ success: boolean; message: string }>("/a8/test", data)
  },

  // 获取模板列表
  getTemplates() {
    return api.get<{
      message: string
      success: boolean
      data: A8Template[] 
}>("/a8/templates")
  },

  // 预览聚合
  previewSubmit(data: { 
    report_ids: number[]
    start_date?: string
    end_date?: string
  }) {
    return api.post<{
      message: string
      success: boolean
      data: {
        existing_dates: never[]
        items: A8PreviewItem[]
        total_hours: number
        missing_dates: string[]
      }
    }>("/a8/preview", data)
  },

  // AI 自动补全
  autoFill(data: { 
    report_ids: number[]
    start_date?: string
    end_date?: string
  }) {
    return api.post<{
      success: boolean
      data: A8WorkHourItem[]
      missing_dates: string[]
      message?: string
    }>("/a8/auto-fill", data)
  },

  // 提交工时
  submitReport(data: {
    report_ids: number[]
    summary: string
    template_id: string
    category_map: Record<string, string>
    confirmed?: boolean
    work_items?: A8SubmitWorkItem[]
  }) {
    return api.post<{
      success: boolean
      need_confirm?: boolean
      message: string
    }>("/a8/submit", data)
  },

  // 保存草稿
  saveDraft(data: {
    report_ids: number[]
    summary: string
    template_id: string
    category_map: Record<string, string>
    work_items?: A8SubmitWorkItem[]
  }) {
    return api.post<{ success: boolean; message: string }>("/a8/save-draft", data)
  },

  // 批量审批
  batchApprove() {
    return api.post<{ success: boolean; message: string }>("/a8/batch-approve")
  },

  // 重新生成单个条目
  regenerateItem(data: {
    report_ids: number[]
    start_date?: string
    end_date?: string
    item: A8WorkHourItem
    prompt?: string
  }) {
    return api.post<{
      success: boolean
      data: A8WorkHourItem
      message?: string
    }>("/a8/regenerate-item", data)
  },
}
