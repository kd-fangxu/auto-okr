## Why

当前 auto-okr 项目已有 Jira MCP 服务（jira-mcp-python），支持通过 MCP 协议获取 Jira issues。但用户需要在应用内直接查看自己的 Jira 任务，而不需要通过外部 AI 客户端连接 MCP。需要在 auto-okr 菜单下新增 Jira 面板，将 Jira MCP 的核心能力抽取到后端 API，前端展示用户的 Jira 任务看板。

## What Changes

1. **后端：新增 Jira Service 层**
   - 将 `mcp/jira-mcp-python/src/jira_client.py` 的核心逻辑抽取为后端服务
   - 新增 `backend/app/services/jira_service.py`，封装 Jira 登录、获取 issues、获取项目列表
   - 支持从数据库 settings 表读取 Jira 配置（URL、用户名、密码）

2. **后端：新增 Jira API**
   - 新增 `backend/app/api/jira.py`
   - `GET /api/jira/issues` — 获取当前用户的 issues（支持 JQL 参数和预设查询）
   - `GET /api/jira/projects` — 获取项目列表
   - `GET /api/jira/queries` — 获取预设查询列表
   - `GET /api/jira/config` — 获取 Jira 配置
   - `POST /api/jira/config` — 保存 Jira 配置
   - `POST /api/jira/test` — 测试 Jira 连接

3. **前端：新增 Jira 看板页面**
   - 新增 `frontend/src/views/okr/JiraBoard.vue`
   - 任务列表展示（key、summary、status、priority、assignee、updated）
   - 预设查询快捷切换（我的任务、我的 Bug、最近更新、Sprint 任务）
   - 自定义 JQL 查询支持
   - 状态筛选、优先级筛选

4. **前端：新增 Jira 配置页面**
   - 在 Settings 页面增加 Jira 配置区域
   - Jira URL、用户名、密码配置
   - 连接测试按钮

5. **路由和菜单**
   - 在路由中添加 `/okr/jira` 路径
   - 在侧边栏菜单添加「Jira 看板」入口

## Capabilities

### New Capabilities

- `jira-board-backend`: 后端 Jira 服务层和 API，封装 Jira REST API 调用
- `jira-board-frontend`: 前端 Jira 看板页面，展示和管理 Jira 任务

### Modified Capabilities

- `jira-mcp-python`: 复用其 jira_client.py 核心逻辑，不修改 MCP Server 本身

## Impact

- `backend/app/services/jira_service.py`: 新增
- `backend/app/api/jira.py`: 新增
- `backend/app/api/__init__.py`: 注册 jira 路由
- `backend/app/models/database.py`: settings 表已存在，无需修改
- `frontend/src/views/okr/JiraBoard.vue`: 新增
- `frontend/src/views/Settings.vue`: 增加 Jira 配置区域
- `frontend/src/router/index.ts`: 添加路由
- `frontend/src/api/jira.ts`: 新增 API 调用封装
