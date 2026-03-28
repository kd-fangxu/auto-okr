## 1. 环境准备

- [x] 1.1 添加 langchain 依赖到 backend/requirements.txt
- [x] 1.2 安装依赖

## 2. LangChain 框架集成

- [x] 2.1 创建 backend/app/services/agent/ 目录结构
- [x] 2.2 创建 agent factory 模块 (agent/__init__.py, factory.py)
- [x] 2.3 实现 Agent 工厂函数，支持配置 LLM 和 Tools

## 3. MCP Tool 适配器

- [x] 3.1 创建 MCP Tool 适配器模块 (agent/mcp_adapter.py)
- [x] 3.2 实现 MCP 服务到 LangChain Tool 转换
- [x] 3.3 实现 Tool 执行逻辑（子进程通信）

## 4. Git Skill Tool

- [x] 4.1 创建 Git Tool 模块 (agent/git_tool.py)
- [x] 4.2 实现 get_git_commits Tool
- [x] 4.3 实现 get_git_branches Tool
- [x] 4.4 实现 get_git_status Tool

## 5. 测试验证

- [x] 5.1 编写测试脚本验证 Agent 功能
- [x] 5.2 测试 MCP Tools 集成
- [x] 5.3 测试 Git Tools 集成
