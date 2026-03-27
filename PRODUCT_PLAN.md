# Auto-OKR 产品方案

## 1. 产品概述

Auto-OKR 是一个智能工作报告生成工具，帮助开发者自动从 Git 提交记录中生成日报、周报、月报等各类工作总结。

### 目标用户
- 开发者、技术团队
- 需要定期提交工作日报/周报的员工
- 项目管理人员

### 核心价值
- 自动化：从 Git 提交记录自动生成报告
- 智能化：使用 AI 对提交内容进行智能总结和分类
- 可定制：支持自定义提示词模板和报告格式

## 2. 核心功能

### 2.1 Git 项目管理
- 添加/删除/编辑 Git 项目路径
- 支持多个项目
- 自动检测项目 Git 状态

### 2.2 报告生成
- **日报**：当天提交记录汇总
- **周报**：本周提交记录汇总（可自定义周起始日）
- **月报**：本月提交记录汇总
- **自定义主题**：支持自定义时间范围和主题

### 2.3 定时任务
- 可配置的定时生成任务
- 支持每日/每周/每月定时
- 后台静默运行

### 2.4 AI 模型配置
- 支持多种 AI 模型（OpenAI、Claude、本地模型等）
- OpenAI API 兼容接口
- 可配置 API Key、模型名称、温度等参数

### 2.5 提示词模板
- 内置常用模板（日报/周报/月报）
- 支持自定义提示词模板
- 模板变量：项目名、时间范围、提交记录等

### 2.6 报告管理
- 查看历史报告
- 导出报告（Markdown、HTML）
- 复制到剪贴板

## 3. 技术架构

### 3.1 后端（Python）
- **Web 框架**：FastAPI
- **AI 框架**：AgentScope
- **数据库**：SQLite（轻量级，无需额外安装）
- **定时任务**：APScheduler
- **Git 操作**：GitPython 或 subprocess

### 3.2 前端（Vue 3）
- **构建工具**：Vite
- **UI 框架**：Element Plus 或 Ant Design Vue
- **状态管理**：Pinia
- **HTTP 客户端**：Axios

### 3.3 桌面应用
- **Electron**：打包为桌面应用
- **进程通信**：IPC Main/Renderer

### 3.4 目录结构
```
auto-okr/
├── backend/                    # Python 后端
│   ├── app/
│   │   ├── main.py            # FastAPI 主入口
│   │   ├── api/               # API 路由
│   │   ├── models/            # 数据模型
│   │   ├── services/          # 业务逻辑
│   │   ├── tasks/             # 定时任务
│   │   └── utils/             # 工具函数
│   ├── requirements.txt
│   └── database.db            # SQLite 数据库
├── frontend/                   # Vue 前端
│   ├── src/
│   │   ├── components/        # 组件
│   │   ├── views/             # 页面
│   │   ├── stores/            # Pinia 状态
│   │   ├── api/               # API 调用
│   │   └── App.vue
│   ├── package.json
│   └── vite.config.js
├── electron/                   # Electron 主进程
│   ├── main.js
│   └── preload.js
├── package.json               # 根 package.json
└── README.md
```

## 4. 用户流程

### 4.1 初始设置
1. 启动应用
2. 配置 AI 模型（API Key、模型选择）
3. 添加 Git 项目路径
4. 配置报告生成时间

### 4.2 日常使用
1. 应用自动定时生成报告
2. 用户查看/编辑/导出报告
3. 可手动触发报告生成

### 4.3 报告生成流程
1. 定时任务触发
2. 读取用户配置的 Git 项目列表
3. 对每个项目执行 `git log` 获取指定时间范围内的提交
4. 将提交记录格式化
5. 调用 AgentScope 生成报告
6. 保存报告到数据库
7. 通知前端（可选）

## 5. 数据模型

### 5.1 用户配置（settings）
```sql
CREATE TABLE settings (
    id INTEGER PRIMARY KEY,
    key TEXT UNIQUE,
    value TEXT
);
```
存储：
- AI 模型配置（JSON）
- 定时任务配置
- 其他全局设置

### 5.2 Git 项目（projects）
```sql
CREATE TABLE projects (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    path TEXT NOT NULL,
    enabled BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5.3 报告模板（templates）
```sql
CREATE TABLE templates (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,  -- daily, weekly, monthly, custom
    prompt TEXT NOT NULL,
    is_default BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5.4 报告记录（reports）
```sql
CREATE TABLE reports (
    id INTEGER PRIMARY KEY,
    project_id INTEGER,
    template_id INTEGER,
    type TEXT NOT NULL,
    start_date DATE,
    end_date DATE,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id),
    FOREIGN KEY (template_id) REFERENCES templates(id)
);
```

### 5.5 定时任务（scheduled_tasks）
```sql
CREATE TABLE scheduled_tasks (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,  -- daily, weekly, monthly
    cron_expression TEXT,
    project_ids TEXT,   -- JSON array
    template_id INTEGER,
    enabled BOOLEAN DEFAULT 1,
    last_run TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (template_id) REFERENCES templates(id)
);
```

## 6. API 设计

### 6.1 模型配置
- `GET /api/settings/model` - 获取模型配置
- `POST /api/settings/model` - 保存模型配置
- `POST /api/settings/model/test` - 测试模型连接

### 6.2 项目管理
- `GET /api/projects` - 获取项目列表
- `POST /api/projects` - 添加项目
- `PUT /api/projects/:id` - 更新项目
- `DELETE /api/projects/:id` - 删除项目
- `POST /api/projects/:id/validate` - 验证项目 Git 路径

### 6.3 报告模板
- `GET /api/templates` - 获取模板列表
- `POST /api/templates` - 创建模板
- `PUT /api/templates/:id` - 更新模板
- `DELETE /api/templates/:id` - 删除模板

### 6.4 报告生成
- `POST /api/reports/generate` - 手动生成报告
- `GET /api/reports` - 获取报告列表
- `GET /api/reports/:id` - 获取报告详情
- `DELETE /api/reports/:id` - 删除报告
- `GET /api/reports/:id/export` - 导出报告

### 6.5 定时任务
- `GET /api/scheduled-tasks` - 获取定时任务列表
- `POST /api/scheduled-tasks` - 创建定时任务
- `PUT /api/scheduled-tasks/:id` - 更新定时任务
- `DELETE /api/scheduled-tasks/:id` - 删除定时任务
- `POST /api/scheduled-tasks/:id/run` - 立即执行任务

## 7. 前端界面设计

### 7.1 主要页面
1. **仪表盘** - 显示最近报告、任务状态
2. **项目管理** - Git 项目列表管理
3. **报告生成** - 手动生成报告界面
4. **报告历史** - 查看和管理历史报告
5. **模板管理** - 提示词模板管理
6. **定时任务** - 定时任务配置
7. **设置** - AI 模型配置、全局设置

### 7.2 界面布局
- 左侧导航栏
- 主内容区域
- 顶部状态栏（显示定时任务状态）

## 8. 开发计划

### 阶段一：基础框架
1. 搭建 FastAPI 后端框架
2. 搭建 Vue 前端框架
3. 实现数据库初始化
4. 实现基本的前后端通信

### 阶段二：核心功能
1. 实现 Git 提交记录获取
2. 实现 AgentScope 集成
3. 实现报告生成逻辑
4. 实现项目管理 CRUD

### 阶段三：定时任务
1. 实现 APScheduler 集成
2. 实现定时任务管理
3. 实现任务执行日志

### 阶段四：桌面应用
1. 集成 Electron
2. 实现进程间通信
3. 打包和分发

### 阶段五：优化和完善
1. UI/UX 优化
2. 错误处理和日志
3. 性能优化
4. 文档和测试

## 9. 已确定事项

1. **报告格式**：使用 Vditor 组件实现 Markdown 编辑
2. **多用户支持**：单用户模式
3. **通知功能**：报告生成后显示桌面通知
4. **统计功能**：后期再加

## 10. 技术选型详情

### 前端组件
- **Markdown 编辑器**：Vditor（支持即时渲染、所见即所得）
- **UI 框架**：Element Plus（Vue 3 组件库）
- **图表库**：ECharts（后期统计功能使用）

### 后端依赖
- **FastAPI**：Web 框架
- **AgentScope**：AI Agent 框架
- **APScheduler**：定时任务
- **GitPython**：Git 操作
- **SQLite**：数据库
- **Pydantic**：数据验证

### Electron 配置
- **electron-builder**：打包工具
- **electron-updater**：自动更新（可选）