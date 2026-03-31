## Why

随着产品功能扩展，需要构建更清晰的模块化架构。目前的 auto-okr 系统将作为基础模块，未来将接入 AI生产线（自动化开发流程）等新模块。通过重构菜单结构，为后续功能扩展做好准备。

## What Changes

1. **菜单结构重构**
   - 按功能模块划分顶级菜单
   - 每个功能模块下包含其子功能页面

2. **菜单层级设计**
   ```
   ├── 项目管理        # 项目列表管理
   ├── auto-okr       # 工作报告模块
   │   ├── 概览
   │   ├── 报告
   │   ├── 模板
   │   ├── 任务
   │   └── MCP 服务
    ├── AI生产线       # AI 自动化生产（待接入）
    │   ├── 流水线管理
    │   └── 任务监控
   ├── 设置
   └── 帮助
   ```

3. **AI生产线 模块预留**
   - 预留 AI生产线 菜单入口
   - 为未来接入 Web 服务做准备

## Capabilities

### New Capabilities

- `menu-architecture`: 前端菜单架构设计规范
- `ai-production-line-module`: AI生产线 模块预留接口规范

### Modified Capabilities

- 无（当前为全新设计）

## Impact

- `frontend/src/components/Sidebar.vue` - 侧边栏菜单组件
- `frontend/src/router/index.ts` - 路由配置
- 后端 API 设计需支持多模块架构
