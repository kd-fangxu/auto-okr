## Context

### 当前状态
- `mcp/jira-sync-py/` 包含 Jira 认证和 Notion 同步代码
- 已有 `mcp/jira-sync/` (Node.js) 作为 MCP 服务
- 用户不需要 Notion 功能

### 约束
- Python 实现 (更方便集成 LangChain agent)
- MCP stdio 协议
- 复用现有 Jira 认证逻辑

## Goals / Non-Goals

**Goals:**
- 移除 Notion 相关代码
- 实现标准 Python MCP Server
- JQL 查询配置化

**Non-Goals:**
- 不实现 Notion 功能
- 不改动现有 Node.js MCP (`mcp/jira-sync/`)
- 不实现 Jira 写操作 (只读)

## Decisions

### 1. MCP 框架选择
**决定:** 使用 `fastmcp` 框架

**备选:**
- `mcp-server-stdio` (底层 stdio)
- 自定义实现

**理由:** `fastmcp` 简化了工具注册和参数校验

### 2. 项目结构
```
mcp/jira-mcp-python/
├── src/
│   ├── __init__.py
│   ├── server.py          # MCP Server
│   ├── jira_client.py    # Jira API
│   ├── queries.py        # 查询管理
│   └── models.py         # Pydantic models
├── config/
│   └── queries.yaml     # 预设查询
├── pyproject.toml
└── .env
```

### 3. 配置管理
**决定:** JQL 查询存储在 `config/queries.yaml`

**备选:**
- .env 文件
- 数据库

**理由:** YAML 更适合复杂查询结构，便于版本控制

## Risks / Trade-offs

- [风险] 复用现有 jira_auth.py 需清理测试代码
  - 迁移: 提取核心逻辑到 `jira_client.py`

- [风险] Electron 需更新 MCP 配置路径
  - 迁移: 更新 `electron/mcp-manager.js` 中的服务路径
