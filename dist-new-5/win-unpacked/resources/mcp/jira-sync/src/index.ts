import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js'
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js'
import { z } from 'zod'
import { getIssues } from './jiraService.js'
import { getApi } from './tornaService.js'
import fs from 'fs'
import path from 'path'

function loadConfig() {
  const configPath = process.env.MCP_CONFIG_PATH || path.join(process.cwd(), '.env')
  
  if (fs.existsSync(configPath)) {
    const configContent = fs.readFileSync(configPath, 'utf-8')
    const config: Record<string, string> = {}
    configContent.split('\n').forEach(line => {
      const trimmed = line.trim()
      if (trimmed && !trimmed.startsWith('#')) {
        const [key, ...valueParts] = trimmed.split('=')
        if (key && valueParts.length > 0) {
          config[key] = valueParts.join('=').trim()
        }
      }
    })
    
    for (const [key, value] of Object.entries(config)) {
      process.env[key] = value
    }
  }
}

loadConfig()

const server = new McpServer({
  name: 'jira-mcp',
  version: '1.0.0',
  description: 'MCP server for fetching Jira issues'
})

server.registerTool(
  'getJiraIssues',
  {
    title: 'Get Jira Issues',
    description: '获取当前用户的 Jira 问题列表',
    inputSchema: z.object({})
  },
  async () => {
    try {
      return {
        content: [
          {
            type: 'text',
            text: await getIssues()
          }
        ]
      }
    } catch (error: any) {
      return {
        content: [
          {
            type: 'text',
            text: `Error fetching issues: ${error.message}`
          }
        ]
      }
    }
  }
)

server.registerTool(
  'getTornaApi',
  {
    title: 'Get Torna Api',
    description: '根据接口ID获取 Torna 接口信息',
    inputSchema: z.object({
      id: z.string().describe('接口ID')
    })
  },
  async ({ id }: { id: string }) => {
    try {
      return {
        content: [
          {
            type: 'text',
            text: await getApi(id)
          }
        ]
      }
    } catch (error: any) {
      return {
        content: [
          {
            type: 'text',
            text: `Error fetching api: ${error.message}`
          }
        ]
      }
    }
  }
)

server.registerTool(
  'ping',
  {
    title: 'Ping',
    description: '健康检查，返回 pong',
    inputSchema: z.object({})
  },
  async () => {
    return {
      content: [
        {
          type: 'text',
          text: 'pong'
        }
      ]
    }
  }
)

server.registerTool(
  'getServerInfo',
  {
    title: 'Get Server Info',
    description: '获取服务器信息',
    inputSchema: z.object({})
  },
  async () => {
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify({
            name: 'jira-sync',
            version: '1.0.0',
            description: 'MCP server for fetching Jira issues',
            tools: ['getJiraIssues', 'getTornaApi', 'ping', 'getServerInfo']
          }, null, 2)
        }
      ]
    }
  }
)

const transport = new StdioServerTransport()

server.connect(transport).then(() => {
  console.error('Jira MCP Server connected via Stdio')
})
