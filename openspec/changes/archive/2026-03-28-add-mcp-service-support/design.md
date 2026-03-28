## Context

### 当前状态
- 项目是一个 Electron + Vue + Python FastAPI 的桌面应用
- 已存在 mcp/jira-sync 目录，使用 StdioServerTransport
- Electron 启动时自动启动后端服务和前端服务

### 需求背景
- 用户希望 AI 客户端（Cursor、Claude Desktop）能够连接到本地 MCP 服务
- jira-sync 需要动态配置（JIRA API URL、Token、Torna API URL、Token）
- 需要预留扩展性支持未来更多 MCP 服务

### 约束
- MCP 服务给本机使用，不暴露到公网
- 使用固定端口（避免端口冲突）
- 配置存储在共享 SQLite 数据库中

## Goals / Non-Goals

**Goals:**
- 实现 MCP 服务框架，支持独立进程、HTTP 传输
- 改造 jira-sync 支持 HTTP 和动态配置
- 前端提供 MCP 服务管理 UI
- 支持服务启用/禁用配置
- 预留扩展性，支持未来接入更多 MCP 服务

**Non-Goals:**
- MCP 服务的安全认证（本地使用）
- MCP 服务的负载均衡
- 远程 MCP 服务访问

## Decisions

### 1. 进程管理：独立进程 vs 共享进程

**决定：独立进程**

| 维度 | 独立进程 | 共享进程 |
|------|---------|---------|
| 隔离性 | ✓ 一个崩溃不影响其他 | ✗ 全部崩溃 |
| 复杂度 | ✓ 简单 | ✗ 需要进程管理 |
| 调试 | ✓ 独立调试 | ✗ 需要一起启动 |

### 2. 通信方式：HTTP vs Stdio

**决定：HTTP**

- Stdio 只能通过子进程调用，不够通用
- HTTP 可以被任何 MCP 客户端访问
- SDK 原生支持 HttpServerTransport

### 3. 端口分配：固定 vs 动态

**决定：固定端口**

- 简单、可预测
- 方便用户在 AI 客户端配置
- 预留端口段：8090-8099

### 4. 配置存储：数据库 vs 文件

**决定：数据库**

- 与现有应用共享 SQLite
- 前端可直接管理配置
- 支持热更新（重启服务生效）

### 5. jira-sync 改造方案

**决定：创建 MCP 服务适配层**

- 保持原有业务逻辑不变
- 增加 HTTP 传输支持
- 从环境变量改为从数据库读取配置
- 通过命令行参数传入配置或使用共享配置文件

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Electron App                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                   MCP Service Manager                       │ │
│  │   - 进程生命周期管理                                        │ │
│  │   - 端口分配                                                │ │
│  │   - 配置注入                                                │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                              │                                    │
│    ┌────────────┬────────────┼────────────┬──────────────┐       │
│    ▼            ▼            ▼            ▼              ▼       │
│ ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐  ┌──────────┐    │
│ │ jira-  │  │  mcp2  │  │  mcp3  │  │  mcp4  │  │  ...     │    │
│ │ sync   │  │        │  │        │  │        │  │          │    │
│ │ :8091  │  │ :8092  │  │ :8093  │  │ :8094  │  │ :8099    │    │
│ └────────┘  └────────┘  └────────┘  └────────┘  └──────────┘    │
│        │                                                         │
│        └─────────────────────────────────────────────────┘       │
│                          ▲                                        │
│                   AI 客户端访问                                   │
│              (Cursor, Claude Desktop)                            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      共享 SQLite                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  mcp_services 表:                                               │
│  - id, name, enabled, port, config (JSON), created_at          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Data Model

```sql
CREATE TABLE mcp_services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,      -- 服务标识: jira-sync
    display_name TEXT NOT NULL,      -- 显示名称: Jira Sync
    description TEXT,                -- 描述
    enabled INTEGER DEFAULT 1,       -- 启用状态
    port INTEGER NOT NULL,           -- 固定端口
    config_schema TEXT,              -- 配置项 JSON Schema
    config TEXT,                     -- 当前配置 JSON
    command TEXT,                    -- 启动命令 (可选)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## API Design

### MCP 服务 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/mcp-services | 获取所有 MCP 服务 |
| GET | /api/mcp-services/:id | 获取单个服务详情 |
| POST | /api/mcp-services | 创建服务配置 |
| PUT | /api/mcp-services/:id | 更新服务配置 |
| DELETE | /api/mcp-services/:id | 删除服务配置 |
| POST | /api/mcp-services/:id/start | 启动服务 |
| POST | /api/mcp-services/:id/stop | 停止服务 |
| GET | /api/mcp-services/:id/status | 获取服务状态 |

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| MCP 服务启动失败导致应用无法启动 | 增加启动超时和错误处理，单个服务失败不影响其他 |
| 端口被占用 | 启动前检查端口，冲突则报错提示用户 |
| 配置更新后服务未生效 | 需要手动重启服务（后续可考虑热更新） |
| jira-sync 的 .env 改造复杂 | 优先使用共享配置文件，保留 .env 回退 |

## Open Questions

1. **MCP 服务的启动时机**: 是随 Electron 一起启动，还是用户手动启动？
   - 建议：默认随应用启动，可在设置中配置

2. **配置热更新**: 是否需要支持配置修改后自动重启服务？
   - 建议：V1 先不做，通过手动重启实现

3. **其他 MCP 服务的接入方式**: 新的 MCP 服务如何注册？
   - 建议：通过前端 UI 添加服务配置，指定启动命令和端口
