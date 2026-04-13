## 1. 暗黑模式与点击修复

- [x] 1.1 修复 Key 列点击：Key 列 el-link 添加 @click.stop 阻止冒泡，点击跳转 Jira 页面；移除行 click 的跳转逻辑，仅保留选中
- [x] 1.2 修复暗黑模式行选中高亮：通过 CSS 变量 --el-table-current-row-bg-color 和左侧边框实现
- [x] 1.3 添加行 hover 效果优化（暗黑模式下半透明背景）

## 2. 筛选工具栏

- [x] 2.1 在预设查询栏下方新增筛选工具栏组件，包含状态、类型、更新时间、创建时间、项目、经办人筛选器
- [x] 2.2 实现筛选条件 → JQL 拼接逻辑：buildJqlFromFilters() 函数
- [x] 2.3 实现筛选变化自动触发查询，与预设查询和自定义 JQL 互斥
- [x] 2.4 实现筛选条件 localStorage 持久化与恢复
- [x] 2.5 从当前 issue 数据提取去重的项目列表和经办人列表

## 3. 表格排序

- [x] 3.1 给更新时间、创建时间列添加 sortable 属性，实现前端排序
- [x] 3.2 给优先级列添加自定义排序函数（紧急 > 高 > 中 > 低）
- [x] 3.3 排序状态持久化到 localStorage

## 4. 多选与批量操作

- [x] 4.1 表格添加 selection 列（type="selection"），支持多选
- [x] 4.2 表头工具栏显示已选数量 + 批量操作下拉菜单（列出可用状态变更）
- [ ] 4.3 后端新增 POST /jira/issues/batch-transitions 批量状态变更端点
- [x] 4.4 前端调用批量接口，显示确认对话框，处理成功/失败结果（当前前端串行调用单接口）

## 5. 列控制与导出

- [x] 5.1 添加列显示控制下拉菜单（Popover + el-checkbox-group）
- [x] 5.2 通过 v-if 动态控制列的显示/隐藏
- [x] 5.3 实现 CSV 导出功能（纯前端，Blob + download）
- [x] 5.4 列显示状态持久化到 localStorage

## 6. 局域网访问配置

- [x] 6.1 后端 uvicorn 启动参数已为 --host 0.0.0.0，支持局域网访问
- [x] 6.2 前端 vite.config.js 已配置 server.host 为 0.0.0.0
