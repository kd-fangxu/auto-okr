## 1. 项目结构搭建

- [x] 1.1 创建 `mcp/jira-mcp-python/` 目录结构
- [x] 1.2 添加 `pyproject.toml` 依赖配置
- [x] 1.3 创建 `.env` 配置模板

## 2. 核心模块实现

- [x] 2.1 创建 `src/jira_client.py` (从 jira_auth.py 迁移核心逻辑)
- [x] 2.2 创建 `src/queries.py` (查询管理)
- [x] 2.3 创建 `src/models.py` (Pydantic 数据模型)

## 3. MCP Server 实现

- [x] 3.1 创建 `src/server.py` 实现 MCP Server
- [x] 3.2 实现 `get_issues` 工具
- [x] 3.3 实现 `get_projects` 工具
- [x] 3.4 实现 `list_saved_queries` 工具
- [x] 3.5 实现 `ping` 工具

## 4. 配置管理

- [x] 4.1 创建 `config/queries.yaml` 预设查询
- [x] 4.2 实现 queries.yaml 加载逻辑

## 5. 清理旧代码

- [x] 5.1 删除 `mcp/jira-sync-py/notion_*.py`
- [x] 5.2 删除 `mcp/jira-sync-py/jira_to_notion.py`
- [x] 5.3 清理 `.env` 中的 Notion 配置

## 6. Electron MCP Manager 扩展

- [x] 6.1 修改 `electron/mcp-manager.js` 支持 Python 服务
- [x] 6.2 检测服务类型 (Node.js vs Python) 并运行对应命令

## 7. 后端注册

- [ ] 7.1 通过 `/api/mcp-services` 注册 jira-mcp-python 服务
- [ ] 7.2 验证服务可正常启动

**注意**: 需要先安装 backend/requirements.txt 依赖后才能注册服务
