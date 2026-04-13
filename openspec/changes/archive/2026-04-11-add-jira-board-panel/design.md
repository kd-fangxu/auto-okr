## Context

### 当前状态
- 项目已有 `mcp/jira-mcp-python/` MCP Server，包含 `JiraClient` 类，支持登录、获取 issues、获取项目
- Jira 使用内网地址 `http://172.18.169.8:6899`，通过用户名密码登录（非 API Token）
- 后端已有 settings 表可存储配置
- 前端使用 Vue 3 + Element Plus + Pinia

### 需求背景
- 用户希望在 auto-okr 应用内直接查看 Jira 任务
- 不想通过外部 MCP 客户端连接
- 需要一个类似看板的界面，展示自己的任务

### 约束
- 复用 jira-mcp-python 的 JiraClient 逻辑，不重复造轮子
- Jira 配置存储在 settings 表中
- 单用户模式，不需要多用户认证

## Goals / Non-Goals

**Goals:**
- 在后端封装 Jira 服务层，提供 REST API
- 前端提供 Jira 任务看板，支持预设查询和自定义 JQL
- 支持在设置页面配置 Jira 连接信息
- 支持连接测试

**Non-Goals:**
- Jira 任务的编辑/更新（只读展示）
- 看板拖拽排序
- Jira Webhook 实时同步

## Data Model

### Jira 配置（存储在 settings 表）

```sql
-- key: 'jira_config'
-- value: JSON
{
  "url": "http://172.18.169.8:6899",
  "username": "test",
  "password": "test"
}
```

### 预设查询（硬编码在 queries.yaml，与 MCP 共享）

```yaml
queries:
  - name: my_assigned_issues
    description: 当前用户分配的问题
    jql: assignee = currentUser() AND status not in (Done, Closed)
  - name: my_open_bugs
    description: 当前用户的未完成 Bug
    jql: assignee = currentUser() AND issuetype = Bug AND status not in (Done, Closed)
  - name: recent_updated
    description: 最近更新的问题
    jql: updated >= -7d ORDER BY updated DESC
  - name: sprint_issues
    description: 当前 Sprint 中的问题
    jql: sprint in openSprints() ORDER BY priority DESC
```

## API Design

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/jira/config | 获取 Jira 配置（密码脱敏） |
| POST | /api/jira/config | 保存 Jira 配置 |
| POST | /api/jira/test | 测试 Jira 连接 |
| GET | /api/jira/issues | 获取 issues（?jql=xxx 或 ?query_name=xxx） |
| GET | /api/jira/projects | 获取项目列表 |
| GET | /api/jira/queries | 获取预设查询列表 |

## Architecture

```
┌──────────────────────────────────────────────┐
│                  Frontend                     │
│  ┌────────────┐  ┌──────────────────────┐    │
│  │ Settings   │  │ JiraBoard.vue        │    │
│  │ (Jira配置) │  │ - 预设查询切换       │    │
│  │            │  │ - 任务列表表格       │    │
│  │            │  │ - 自定义JQL          │    │
│  └────────────┘  └──────────────────────┘    │
└──────────────────┬───────────────────────────┘
                   │ HTTP (axios)
┌──────────────────▼───────────────────────────┐
│                  Backend (FastAPI)            │
│  ┌──────────────────────────────────────┐    │
│  │  /api/jira/*                         │    │
│  └──────────────┬───────────────────────┘    │
│                 │                            │
│  ┌──────────────▼───────────────────────┐    │
│  │  jira_service.py                     │    │
│  │  - get_client() (lazy init)          │    │
│  │  - get_issues(jql)                   │    │
│  │  - get_projects()                    │    │
│  │  - load_config() / save_config()     │    │
│  └──────────────┬───────────────────────┘    │
│                 │                            │
│  ┌──────────────▼───────────────────────┐    │
│  │  JiraClient (复用 mcp/jira-mcp-python)│    │
│  │  - login()                           │    │
│  │  - get_issues(jql)                   │    │
│  │  - get_projects()                    │    │
│  └──────────────────────────────────────┘    │
│                                              │
│  ┌──────────────────────────────────────┐    │
│  │  SQLite (settings 表)                │    │
│  │  key=jira_config, value={...}        │    │
│  └──────────────────────────────────────┘    │
└──────────────────────────────────────────────┘
```

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| JiraClient 复用导致路径依赖 | 通过 sys.path 添加 mcp 目录，或复制核心类到 backend |
| Jira 登录 session 过期 | 实现自动重新登录机制 |
| 内网 Jira 不可达 | 提供连接测试功能，友好错误提示 |
