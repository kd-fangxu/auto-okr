## 1. 数据库层

- [x] 1.1 在 backend/app/models/database.py 中添加 mcp_services 表定义
- [x] 1.2 初始化表结构时创建 mcp_services 表

## 2. 后端 API

- [x] 2.1 创建 backend/app/api/mcp_services.py，定义 Pydantic 模型
- [x] 2.2 实现 GET /api/mcp-services 获取所有服务
- [x] 2.3 实现 POST /api/mcp-services 创建服务配置
- [x] 2.4 实现 PUT /api/mcp-services/:id 更新服务配置
- [x] 2.5 实现 DELETE /api/mcp-services/:id 删除服务配置
- [x] 2.6 实现 POST /api/mcp-services/:id/start 启动服务
- [x] 2.7 实现 POST /api/mcp-services/:id/stop 停止服务
- [x] 2.8 实现 GET /api/mcp-services/:id/status 获取服务状态
- [x] 2.9 在 backend/app/api/__init__.py 中注册 MCP 服务路由

## 3. Electron MCP 服务管理器

- [x] 3.1 在 electron/ 目录下创建 mcp-manager.js 模块
- [x] 3.2 实现 MCP 进程管理：启动、停止、状态监控
- [x] 3.3 实现配置注入：生成共享配置文件
- [x] 3.4 在 electron/main.js 中集成 MCP 管理器
- [x] 3.5 修改启动顺序：Backend → MCP Services → Frontend

## 4. jira-sync MCP 改造

- [x] 4.1 安装 jira-sync 依赖（mcp 目录内）
- [x] 4.2 改造 src/index.ts：从 StdioServerTransport 改为 HttpServerTransport
- [x] 4.3 改造 src/index.ts：支持从配置文件读取环境变量
- [x] 4.4 改造 src/jiraService.ts：支持从配置读取 JIRA 配置
- [x] 4.5 改造 src/tornaService.ts：支持从配置读取 Torna 配置
- [x] 4.6 构建 jira-sync: npm run build

## 5. 前端 MCP 管理页面

- [x] 5.1 创建 frontend/src/views/McpServices.vue 主页面
- [x] 5.2 创建 frontend/src/components/mcp/McpServiceList.vue 列表组件
- [x] 5.3 创建 frontend/src/components/mcp/McpServiceForm.vue 表单组件
- [x] 5.4 在 frontend/src/router/index.js 中添加路由
- [x] 5.5 在侧边栏添加 MCP 服务管理入口

## 6. 初始化数据

- [x] 6.1 添加 jira-sync 默认服务配置到数据库
- [x] 6.2 配置 jira-sync 的端口为 8091
