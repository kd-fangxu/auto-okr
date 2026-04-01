import api from './index'

export interface JiraConfig {
  url?: string
  username?: string
  password?: string
  run_in_background?: boolean
}

export interface JiraIssue {
  id: string
  key: string
  fields: {
    summary?: string
    issuetype?: { name: string; iconUrl?: string }
    status?: { name: string }
    priority?: { name: string; iconUrl?: string }
    assignee?: { displayName?: string; name?: string }
    reporter?: { displayName?: string; name?: string }
    updated?: string
    created?: string
    labels?: string[]
  }
}

export interface JiraProject {
  id: string
  key: string
  name: string
}

export interface JiraQuery {
  name: string
  description: string
  jql: string
}

export const jiraApi = {
  // 获取配置
  getConfig() {
    return api.get<{ configured: boolean; url?: string; username?: string; password?: string }>('/jira/config')
  },

  // 保存配置
  saveConfig(config: JiraConfig) {
    return api.post('/jira/config', config)
  },

  // 测试连接
  testConnection(config: JiraConfig) {
    return api.post<{ success: boolean; message: string }>('/jira/test', config)
  },

  // 获取 issues（支持分页）
  getIssues(params: { jql?: string; query_name?: string; page?: number; page_size?: number }) {
    return api.get<{
      count: number;
      issues: JiraIssue[];
      total: number;
      page: number;
      page_size: number;
      total_pages: number;
    }>('/jira/issues', { params })
  },

  // 获取项目列表
  getProjects() {
    return api.get<{ count: number; projects: JiraProject[] }>('/jira/projects')
  },

  // 获取预设查询
  getQueries() {
    return api.get<{ count: number; queries: JiraQuery[] }>('/jira/queries')
  },

  // 获取 issue 可用的状态变更
  getTransitions(issueKey: string) {
    return api.get<{ transitions: { id: string; name: string }[] }>(`/jira/issues/${issueKey}/transitions`)
  },

  // 执行状态变更
  doTransition(issueKey: string, transitionId: string) {
    return api.post(`/jira/issues/${issueKey}/transitions`, { transition_id: transitionId })
  },
}
