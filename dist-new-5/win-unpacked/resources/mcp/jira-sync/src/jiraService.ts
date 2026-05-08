import axios from 'axios'
import dotenv from 'dotenv'

// 加载环境变量
dotenv.config()

// 获取环境变量
const JIRA_API_URL = process.env.JIRA_API_URL || ''
const JIRA_TOKEN = process.env.JIRA_TOKEN || ''

// 创建 axios 实例
const client = axios.create({
  baseURL: JIRA_API_URL,
  headers: {
    'Content-Type': 'application/x-www-form-urlencoded',
    Cookie: JIRA_TOKEN,
    'Accept-Encoding': 'identity' // 禁用压缩以避免解压错误
  },
  timeout: 10000 // 10秒超时
})

// 问题接口定义
interface IssueItem {
  key: string
  summary: string
}
interface Issue {
  issueTable: {
    table: IssueItem[]
  }
}

// 获取问题列表
export const getIssues = async () => {
  try {
    const formData = new URLSearchParams()
    formData.append('startIndex', '0')
    formData.append('filterId', '-1')
    formData.append(
      'jql',
      'resolution = Unresolved AND status in (新增, 重新打开, 开发中) AND updated >= -5w AND assignee in (currentUser()) ORDER BY updatedDate DESC'
    )
    formData.append('useUserColumns', 'true')
    formData.append('layoutKey', 'split-view')
    const response = await client.post<Issue>('', formData)
    const data = response?.data?.issueTable?.table ?? []
    return data
      .map(issue => {
        const { key, summary } = issue
        return JSON.stringify({ key, summary }, null, 2)
      })
      .join('\n')
  } catch (error: any) {
    console.error('Error fetching issues:', error)
    throw error
  }
}
