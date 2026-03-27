# 任务列表 (Tasks)

- [ ] 任务 1：将全局的阻塞式删除确认替换为无阻塞的气泡确认 (`el-popconfirm`)。
  - [ ] 子任务 1.1：在 `Projects.vue` 中使用 `<el-popconfirm>` 重构 `deleteProject` 操作。
  - [ ] 子任务 1.2：在 `Templates.vue` 中使用 `<el-popconfirm>` 重构 `deleteTemplate` 操作。
  - [ ] 子任务 1.3：在 `Tasks.vue` 中使用 `<el-popconfirm>` 重构 `deleteTask` 操作。

- [ ] 任务 2：为剩余的视图补充带有操作引导的空状态。
  - [ ] 子任务 2.1：为 `Tasks.vue` 的表格添加 `<template #empty>`，并放入“新建任务”按钮。
  - [ ] 子任务 2.2：为 `Dashboard.vue` 的“最近报告”区域补充带有“去生成”按钮的空状态。

- [ ] 任务 3：为“定时任务”模块补充完善的表单校验。
  - [ ] 子任务 3.1：在 `Tasks.vue` 中为 `name`, `type` 和 `cron_expression` 定义必填校验规则。
  - [ ] 子任务 3.2：将规则绑定到 `<el-form>` 上，并在 `submitForm` 触发时进行校验。

- [ ] 任务 4：优化 `Reports.vue` 中的生成报告表单体验。
  - [ ] 子任务 4.1：当生成对话框被关闭时（非取消按钮），保留用户已输入的数据，除非用户点击了顶部的“新建报告”按钮重置。

# 任务依赖 (Task Dependencies)
- 任务 1, 2, 3 和 4 由于涉及不同的 UI 区域或独立的组件逻辑，均可并行执行。