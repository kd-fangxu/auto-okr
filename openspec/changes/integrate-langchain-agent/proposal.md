## Why

当前项目使用直接调用 OpenAI API 的方式生成内容，无法满足复杂场景下的智能体需求。通过集成 LangChain 框架，可以构建具有工具调用能力的智能体，支持 MCP 服务集成和自定义 Skill，从而实现更强大的自动化工作流。

## What Changes

1. **LangChain 智能体框架集成**
   - 引入 LangChain 库
   - 创建 Agent 基础设施，支持 Tools 调用

2. **MCP 工具适配器**
   - 开发 MCP to LangChain Tools 转换器
   - 将已有的 MCP 服务（jira-sync、echo）集成到 Agent 工具集

3. **Git Skill 工具**
   - 开发 Git 操作 LangChain Tool
   - 支持获取提交记录、分支信息等

4. **保留现有 AI 服务**
   - 现有 `ai_service.py` 保持不变
   - 新智能体作为独立服务运行

## Capabilities

### New Capabilities

- `langchain-agent-framework`: LangChain 智能体框架基础架构
- `mcp-tool-adapter`: MCP 服务适配 LangChain Tools
- `git-skill-tool`: Git 操作 Skill 封装为 LangChain Tool

### Modified Capabilities

- 无（现有 AI 服务保持不变）

## Impact

- `backend/requirements.txt`: 添加 langchain 依赖
- `backend/app/services/`: 新增 agent 服务目录
- `backend/app/api/`: 新增 agent 相关 API（如有需要）
