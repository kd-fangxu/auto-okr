## Why

当前 `mcp/jira-sync-py` 存在以下问题：
1. **Notion 强耦合** - 包含 `notion_sync.py`、`notion_stats.py`、`jira_to_notion.py`，但用户不需要 Notion 操作
2. **JQL 硬编码** - 查询逻辑写死在 `.env` 文件中，无法动态配置
3. **非标准 MCP** - 只是独立脚本，未实现 MCP 协议

**注意**: 此 MCP 与现有的 `mcp/jira-sync/` (Node.js) 完全无关，是全新的 Python 实现。

需要重构为纯 Python MCP 服务，只提供 Jira 查询能力，并支持可配置的查询预设。

## What Changes

1. **移除 Notion 相关代码**
   - 删除 `notion_sync.py`、`notion_stats.py`、`jira_to_notion.py`
   - 删除 Notion 相关的 env 配置

2. **JQL 查询配置化**
   - 创建 `config/queries.yaml` 存放预设查询
   - 支持通过工具参数动态传入 JQL

3. **实现 Python MCP Server**
   - 使用 `fastmcp` 实现 MCP 协议
   - 工具：`get_issues`、`get_projects`、`list_saved_queries`、`ping`

4. **数据模型抽象**
   - 使用 Pydantic 定义 Jira Issue、Project 等数据模型

5. **后端注册**
   - 通过现有 `/api/mcp-services` 注册服务

6. **Electron MCP Manager 扩展**
   - 支持运行 Python MCP 服务

## Capabilities

### New Capabilities
- `jira-mcp-server`: Python MCP Server 实现规范

### Modified Capabilities
- 无

## Impact

- 删除 `mcp/jira-sync-py/notion_*.py`
- 新增 `mcp/jira-mcp-python/` (全新目录)
- 修改 `electron/mcp-manager.js` 支持 Python
- 通过 `/api/mcp-services` 注册
