## 1. 基础架构设置 (Infrastructure Setup)

- [x] 1.1 在 `frontend/src/main.ts` 中安装并注册 Pinia。
- [x] 1.2 创建 `frontend/src/stores/` 目录。

## 2. Store 模块实现 (Store Implementation)

- [x] 2.1 实现 `projectStore`：封装项目列表获取、添加、编辑、删除的 API 调用和状态。
- [x] 2.2 实现 `reportStore`：封装报告生成、历史报告获取、类型翻译等逻辑。
- [x] 2.3 实现 `taskStore`：封装定时任务的增删改查逻辑。
- [x] 2.4 实现 `templateStore`：封装提示词模板的管理逻辑。
- [x] 2.5 实现 `settingStore`：封装 AI 模型配置和系统设置的持久化逻辑。

## 3. 视图层重构 (View Refactoring)

- [x] 3.1 重构 `Dashboard.vue`：迁移统计数据和最近报告的获取逻辑到对应的 Store。
- [x] 3.2 重构 `Projects.vue`：迁移项目管理的业务逻辑到 `projectStore`。
- [x] 3.3 重构 `Reports.vue`：迁移报告生成和历史查看逻辑到 `reportStore`。
- [x] 3.4 重构 `Tasks.vue`：迁移定时任务管理逻辑到 `taskStore`。
- [x] 3.5 重构 `Templates.vue`：迁移模板管理逻辑到 `templateStore`。
- [x] 3.6 重构 `Settings.vue`：迁移设置管理逻辑到 `settingStore`。

## 4. 验证与清理 (Verification & Cleanup)

- [x] 4.1 全面测试：确保所有页面的 CRUD 操作和状态更新正常工作。
- [x] 4.2 代码清理：删除视图组件中不再需要的直接 `api` 导入和重复的 interface 定义。
