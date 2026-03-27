# Auto-OKR

AI 驱动的工作报告生成工具，基于 AgentScope 框架，自动从 Git 提交记录生成日报、周报、月报。

## 功能特性

- 支持多个 Git 项目管理
- 自动从 Git 提交记录生成报告
- 支持日报、周报、月报等多种报告类型
- 可配置的 AI 模型（OpenAI、Claude、本地模型等）
- 自定义提示词模板
- 定时任务自动生成报告
- Markdown 编辑器（Vditor）预览和编辑
- 桌面通知提醒

## 技术栈

- **后端**: Python, FastAPI, AgentScope, SQLite
- **前端**: Vue 3, Vite, Element Plus, Vditor
- **桌面应用**: Electron

## 安装和运行

### 前置要求

- Python 3.8+
- Node.js 16+
- Git

### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

### 3. 安装根目录依赖

```bash
npm install
```

### 4. 开发模式运行

```bash
# 同时启动后端、前端和 Electron
npm run dev

# 或者分别启动
npm run dev:backend   # 启动后端服务
npm run dev:frontend  # 启动前端开发服务器
npm run dev:electron  # 启动 Electron
```

### 5. 打包应用

```bash
npm run build
```

## 使用说明

1. **配置 AI 模型**
   - 进入设置页面
   - 选择模型提供商（OpenAI、Claude 等）
   - 填写 API Key 和模型配置
   - 点击"测试连接"验证配置

2. **添加 Git 项目**
   - 进入项目管理页面
   - 点击"添加项目"
   - 填写项目名称和 Git 仓库路径

3. **生成报告**
   - 进入报告生成页面
   - 选择项目、模板和时间范围
   - 点击"生成报告"

4. **配置定时任务**
   - 进入定时任务页面
   - 创建新任务，设置执行时间和项目
   - 系统将自动生成报告

## 项目结构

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
│   └── requirements.txt
├── frontend/                   # Vue 前端
│   ├── src/
│   │   ├── components/        # 组件
│   │   ├── views/             # 页面
│   │   ├── stores/            # Pinia 状态
│   │   ├── api/               # API 调用
│   │   └── App.vue
│   └── package.json
├── electron/                   # Electron 主进程
│   ├── main.js
│   └── preload.js
├── package.json               # 根 package.json
└── README.md
```

## 许可证

MIT License