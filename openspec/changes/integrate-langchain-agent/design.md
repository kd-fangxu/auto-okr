## Context

### 当前状态
- 项目使用直接调用 OpenAI API 的方式生成内容
- 已有 MCP 服务（jira-sync、echo）可通过子进程调用
- 需要构建智能体框架以支持复杂工作流

### 需求
- 使用 LangChain 框架构建智能体
- 智能体能够调用 MCP 服务作为工具
- 智能体能够调用自定义 Git Skill

## Goals / Non-Goals

**Goals:**
- 集成 LangChain 框架
- 实现 MCP to LangChain Tools 适配器
- 实现 Git Skill Tool
- 智能体能够自主选择和调用工具

**Non-Goals:**
- 对话式交互（当前不需要）
- 复杂的 Agent 编排
- 持久化记忆

## Decisions

### 1. LangChain 版本

**决定：LangChain 1.0+**

- 使用最新的 LangChain 1.0+ 版本
- 使用 LangChain Community 获取 MCP 集成支持

### 2. Agent 类型

**决定：LangChain Agent + Tools**

- 使用 `langchain.agents` 创建 Agent
- Agent 负责决策何时调用 Tool
- Tools 封装为标准 LangChain Tool 接口

### 3. MCP 集成方式

**决定：通过子进程调用 MCP 服务**

- 复用现有的 MCP 启动/管理逻辑
- MCP 服务通过 stdio 通信
- 包装为 LangChain Tool

### 4. Git Skill 实现

**决定：直接调用 Git 命令**

- 使用 Python 的 subprocess 调用 git 命令
- 封装为 LangChain Tool
- 支持获取提交记录、分支列表等

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LangChain Agent                            │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│   │ MCP Tools   │    │ Git Tool    │    │ Other Tools │  │
│   │ (jira-sync) │    │ (commits)   │    │             │  │
│   └──────┬──────┘    └──────┬──────┘    └──────┬──────┘  │
│          │                   │                   │           │
│          └───────────────────┴───────────────────┘           │
│                              │                               │
│                     ┌─────────┴─────────┐                     │
│                     │   Agent Core      │                     │
│                     │   (LangChain)    │                     │
│                     └─────────┬─────────┘                     │
│                               │                               │
│                               ▼                               │
│                     ┌───────────────────┐                    │
│                     │   LLM (OpenAI)    │                    │
│                     └───────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

## Open Questions

1. **Agent 如何暴露给外部？**
   - 方案 A：通过 FastAPI 提供 REST API
   - 方案 B：通过 MCP 协议暴露
   - 建议：先做方案 A，后续可扩展

2. **Tool 调用结果如何处理？**
   - 直接返回给 LLM 进行下一步决策
   - 需要考虑超时和错误处理
