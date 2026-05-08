import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js'
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js'
import { z } from 'zod'

const server = new McpServer({
  name: 'echo-mcp',
  version: '1.0.0',
  description: 'Echo MCP service for testing'
})

server.registerTool(
  'echo',
  {
    title: 'Echo',
    description: '回显输入的内容，用于测试 MCP 服务是否正常工作',
    inputSchema: z.object({
      message: z.string().describe('要回显的消息')
    })
  },
  async ({ message }: { message: string }) => {
    return {
      content: [
        {
          type: 'text',
          text: `Echo: ${message}`
        }
      ]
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
            name: 'echo-mcp',
            version: '1.0.0',
            description: 'Echo MCP service for testing',
            tools: ['echo', 'ping', 'getServerInfo']
          }, null, 2)
        }
      ]
    }
  }
)

const transport = new StdioServerTransport()

server.connect(transport).then(() => {
  console.error('Echo MCP Server connected via Stdio')
})
