## Context

当前 Jira 看板使用 el-table 展示数据，后端通过 Jira REST API 查询。V1 已实现基本展示、预设查询、JQL 自定义查询和右键菜单。筛选逻辑全部走后端 JQL 查询。前端使用 Element Plus 组件库 + 暗黑主题 CSS 变量。

项目技术栈：Vue 3 + TypeScript + Element Plus + Vite，后端 Python FastAPI + SQLite。

## Goals / Non-Goals

**Goals:**
- 修复 Key 点击与行点击的事件冲突
- 修复暗黑模式下表格行选中高亮对比度
- 提供前端筛选工具栏，用户无需写 JQL 即可多维度筛选
- 支持表格排序、多选批量操作、列控制、CSV 导出

**Non-Goals:**
- 不实现看板视图（Board View / Kanban），仅增强列表视图
- 不接入 Jira Webhook 实时推送
- 不支持自定义字段筛选（仅支持标准字段）

## Decisions

### 1. 筛选实现：前端组合 JQL 发送后端

**选择：** 筛选器选好条件后，前端根据条件拼接 JQL 字符串，调用现有的 `GET /jira/issues?jql=xxx` 接口。

**原因：**
- 后端已支持任意 JQL 查询，无需新增 API
- Jira 的查询能力远强于前端过滤，直接用 JQL 性能更好
- 减少后端改动量

**替代方案：** 前端全量拉数据后本地过滤 — 拒绝，数据量可能很大（1000+），且 Jira 的 JQL 更高效。

### 2. 筛选器 UI：el-select + el-date-picker 组合

**选择：** 在预设查询和 JQL 输入栏之间插入一行筛选工具栏，使用 el-select 多选 + el-date-picker 范围选择。

**原因：**
- 与项目现有 UI 风格一致
- Element Plus 组件原生支持暗黑模式
- 筛选条件变化时自动拼接 JQL 并刷新数据

### 3. Key 点击与行点击分离

**选择：** Key 列使用 el-link，点击事件 stopPropagation 阻止冒泡到行的 click 事件。行 click 事件仅选中行，不再做任何跳转。

### 4. 暗黑模式行选中

**选择：** 通过 CSS `:deep()` 覆盖 Element Plus 的 `--el-table-current-row-bg-color` 变量，使用半透明蓝色（`rgba(88, 166, 255, 0.12)`），配合左侧 3px 蓝色边框标识选中行。

### 5. 批量操作

**选择：** el-table 的 `@selection-change` 多选 + 表头工具栏显示已选数量 + 批量状态变更按钮。批量变更通过后端新增 `POST /jira/issues/batch-transitions` 端点实现，并发调用单 issue 变更接口。

### 6. CSV 导出

**选择：** 纯前端实现 — 将当前 issues 数据格式化为 CSV，通过 Blob + download 触发浏览器下载。不需要后端支持。

## Risks / Trade-offs

- [JQL 拼接安全性] → 前端拼接的 JQL 由受控的 el-select 值组合，非用户自由输入（自定义 JQL 输入已有独立入口），风险可控
- [批量操作限流] → Jira Server 可能对并发请求有限制 → 批量接口加 100ms 间隔串行执行
- [筛选器状态管理] → 筛选条件与预设查询、JQL 输入可能冲突 → 设计互斥逻辑：选择筛选条件时清空 JQL 输入，反之亦然
- [列显示控制] → Element Plus 的 TableColumn 的 `visible` 属性在 v2 中不支持动态切换 → 使用 v-if 重新渲染列

## Migration Plan

无需数据库迁移。纯前端 + 少量后端改动，部署后立即生效。后端新增的批量接口是增量 API，不影响现有功能。

## Open Questions

- 是否需要将筛选条件持久化到 localStorage？（建议做，提升体验）
- 批量操作是否需要二次确认弹窗？（建议做，防止误操作）
