# CLAUDE.md

Auto-OKR 是一款 AI 驱动的工作报告生成工具，自动从 Git 提交记录生成日报、周报和月报。基于 Electron + Vue 3 + Python FastAPI 构建的桌面应用。

## 项目结构

```
auto-okr/
├── electron/           # Electron 主进程
│   ├── main.js         # 主入口 - 窗口管理、后端进程、IPC 处理
│   ├── mcp-manager.js  # MCP 服务进程管理
│   └── preload.js      # 渲染进程安全桥接
├── frontend/          # Vue 3 前端
│   └── src/
│       ├── views/      # 页面组件
│       ├── stores/     # Pinia 状态管理
│       └── router/     # Vue Router（hash 模式）
├── backend/           # Python FastAPI 后端
│   ├── app/
│   │   ├── api/        # API 路由模块
│   │   ├── models/     # 数据库模型（SQLite/aiosqlite）
│   │   ├── services/   # 业务逻辑
│   │   └── tasks/      # APScheduler 定时任务
│   ├── python39/       # Python 3.9.13 嵌入式环境
│   └── run_backend.py  # 后端启动脚本
├── scripts/            # 构建和工具脚本
├── mcp/                # MCP 服务定义
└── build/              # 构建资源（图标、安装脚本）
```

## 开发命令

```bash
# 安装所有依赖
npm run install:all

# 开发模式
npm run dev              # 同时启动后端 + 前端
npm run dev:backend      # Python FastAPI (http://127.0.0.1:8000)
npm run dev:frontend     # Vue 开发服务器 (http://localhost:5173)
npm run dev:electron     # Electron 应用（需先启动前端）

# 构建发布版本
npm run build:win        # Windows 构建（含 prepare:python）
npm run build:frontend    # 仅构建前端
```

## 架构说明

### Electron 主进程 (electron/main.js)

- 管理应用生命周期，支持单实例锁定
- 生产环境使用嵌入式 Python 启动后端，开发环境使用系统 Python
- 窗口管理（最小化/最大化/关闭到托盘）
- 窗口控制 IPC 和 MCP 服务管理

### 后端 (backend/app/)

**API 路由：**
- `reports.py` - 报告 CRUD 和生成
- `templates.py` - 报告模板（日报/周报/月报）
- `projects.py` - Git 仓库配置
- `tasks.py` - 定时任务管理
- `settings.py` - 键值配置
- `a8.py` - A8 工时集成
- `jira.py` - Jira 集成
- `mcp_services.py` - MCP 服务注册

**业务服务：**
- `report_service.py` - 报告生成编排
- `git_service.py` - Git 提交提取
- `ai_service.py` - AI 模型调用（OpenAI）
- `a8_service.py` - A8 工时 API 客户端
- `a8_auto_fill_agent.py` - 自动填写 A8 工时 AI Agent
- `jira_service.py` - Jira API 客户端

**数据模型（SQLite）：**
- `projects` - Git 仓库（名称、路径、git路径、启用状态）
- `templates` - 报告提示词模板
- `reports` - 生成报告（含内容、元数据）
- `scheduled_tasks` - Cron 定时自动化任务
- `mcp_services` - 外部 MCP 配置
- `settings` - 键值存储

### MCP 服务 (mcp/)

MCP 服务作为独立操作系统进程运行，由 `mcp-manager.js` 管理。通过 HTTP 端口与后端通信。

## 后端端口配置

- 默认端口：8000
- Electron 主进程等待后端就绪后再加载前端
- 数据目录：`--data-dir <path>` 或 `AUTO_OKR_DATA_DIR` 环境变量

## A8 集成注意事项

### URL 尾部斜杠 Bug

A8 地址**不能有尾部斜杠**。如果数据库中存储 `http://pp.bosssoft.com.cn:28101/`（带斜杠），登录会失败并提示"未获取到有效 Cookie"，因为代码追加 `/seeyon/main.do` 会导致双斜杠。

**修复：** `a8_service.py` 中使用 `base_url = a8_url.rstrip("/")`

### A8 模板 ID

正确的 template_id 是 `17753127188530`。

### A8 cap4 REST API

使用 `/seeyon/rest/cap4/form/saveOrUpdate` 提交工时：
1. 有效的 A8 会话（Cookie 认证）
2. 正确的 Referer 头（来自 cap4 表单页面）
3. 正确的 formmain_0471 字段结构

**API 错误码：**
- `1003`: "操作异常" - 验证错误
- `3003`: 数据验证错误（含字段详情）
- `3006`: "无权操作" - 会话/权限问题

## 打包架构

### 嵌入式 Python 策略

生产构建使用嵌入式 Python 3.9.13 替代 PyInstaller：
- `backend/python39/` - 嵌入式 Python 环境（约 155MB）
- `backend/run_backend.py` - 后端入口脚本
- 依赖通过 `npm run prepare:python` 安装

### 构建流程

```bash
npm run build:win
├── build:frontend     # Vite 构建到 frontend/dist
├── prepare:python     # 安装依赖到 python39/
└── electron-builder   # 打包（带嵌入式 Python）
```

### extraResources 配置

```json
{
  "from": "backend",
  "to": "backend",
  "filter": ["**/*", "!**/dist/**", "!**/build/**", "!**/__pycache__/**", "!**/*.spec"]
}
```

## OpenSpec 工作流

项目使用 OpenSpec 进行变更管理：

```bash
# 提出新变更
/openspec-propose

# 执行变更任务
/openspec-apply-change

# 归档已完成变更
/openspec-archive-change
```

变更存储在 `openspec/changes/` 目录下，包含 proposal、design 和 tasks 文件。