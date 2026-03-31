## Why

Jira 看板 V1 实现了基本的数据展示和右键菜单，但交互体验存在多个问题：Key 列点击触发了整行跳转而非仅 Key 链接跳转、行选中高亮未适配暗黑模式导致对比度不足、缺少常用筛选维度导致用户需要手动写 JQL。此外从产品视角看，缺少排序、批量操作、快捷筛选等效率工具。

## What Changes

- **Key 点击跳转，行点击不跳转**：分离 Key 链接点击和行点击事件，Key 链接在新窗口打开 Jira 页面，行点击仅选中不高亮跳转
- **暗黑模式选中效果**：修复 `highlight-current-row` 在暗黑主题下的高亮色，使用半透明蓝色背景 + 左侧边框标识
- **筛选工具栏**：新增常用筛选维度，前端组合 JQL 发送到后端：
  - 按状态筛选（多选：新增、开发中、开发完成、联调中、暂缓、关闭）
  - 按类型筛选（多选：BUG及数据问题、编码任务、需求）
  - 按优先级筛选
  - 按更新时间范围筛选（最近 1 天/3 天/7 天/30 天/自定义）
  - 按创建时间范围筛选
  - 按项目筛选（从 issue 数据中提取去重的项目列表）
  - 按经办人筛选
- **表格排序**：支持按更新时间、创建时间、优先级列排序
- **批量操作**：支持多选 issue，批量执行状态变更
- **列显示控制**：用户可勾选显示/隐藏列
- **导出功能**：将当前表格数据导出为 CSV

## Capabilities

### New Capabilities

- `jira-board-filtering`: 筛选工具栏 — 前端组合 JQL 实现多维度筛选，包括状态、类型、优先级、时间范围、项目、经办人
- `jira-board-table-enhancements`: 表格增强 — 排序、多选批量操作、列显示控制、CSV 导出
- `jira-board-theme-fix`: 暗黑模式修复 — 行选中高亮色、Key 链接点击与行点击分离

### Modified Capabilities

- 无

## Impact

- `frontend/src/views/okr/JiraBoard.vue` — 主要修改文件，大幅重构模板和逻辑
- `frontend/src/api/jira.ts` — 可能新增批量状态变更 API
- `backend/app/api/jira.py` — 可能新增批量状态变更端点
- `backend/app/services/jira_service.py` — 同上
