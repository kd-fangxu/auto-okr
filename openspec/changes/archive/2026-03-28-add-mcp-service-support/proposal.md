## Why

当前项目需要支持 MCP（Model Context Protocol）服务，使 AI 客户端（如 Cursor、Claude Desktop）能够在本地连接到这些服务。现有的 jira-sync MCP 使用 Stdio 传输，无法被外部客户端访问。通过改造为 HTTP 传输并集成到 Electron 应用中，可以实现：

1. 应用启动时自动启动 MCP 服务
2. 通过 UI 动态配置各 MCP 服务的参数
3. 预留扩展性，支持未来接入更多 MCP 服务

## What Changes

1. **MCP 服务框架**
   - 设计通用的 MCP 服务管理机制
   - 支持独立进程、HTTP 传输、固定端口
   - 服务可配置启用/禁用

2. **jira-sync 改造**
   - 将 StdioServerTransport 改为 HttpServerTransport
   - 支持从数据库读取配置而非 .env 文件

3. **数据层**
   - 新增 mcp_services 表存储服务配置
   - 后端 API 支持 MCP 服务的 CRUD

4. **前端 UI**
   - MCP 服务管理页面
   - 服务配置编辑弹窗
   - 显示服务状态和端口信息

5. **Electron 集成**
   - 启动时自动启动所有已启用的 MCP 服务
   - 支持动态重启服务

## Capabilities

### New Capabilities

- `mcp-service-framework`: MCP 服务管理框架，支持独立进程、HTTP 传输、固定端口分配
- `mcp-service-config`: MCP 服务配置管理，支持 CRUD 和启用/禁用
- `mcp-service-ui`: MCP 服务管理界面，配置和查看服务状态
- `mcp-jira-sync`: Jira Sync MCP 服务集成改造

### Modified Capabilities

- 无

## Impact

- `electron/main.js`: 添加 MCP 服务进程管理
- `backend/app/api/`: 新增 MCP 服务相关 API
- `backend/app/models/database.py`: 新增 mcp_services 表
- `frontend/src/views/`: 新增 MCP 管理页面
- `frontend/src/components/`: 新增 MCP 相关组件
- `mcp/jira-sync/`: 改造为 HTTP 传输，支持动态配置
