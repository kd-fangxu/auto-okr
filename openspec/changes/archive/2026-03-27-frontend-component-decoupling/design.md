## Context

当前前端（Vue 3）代码结构中，视图组件（Views）直接负责 API 调用和局部状态管理。这导致了以下问题：
- **逻辑分散**：相同的 API 调用（如获取项目列表）可能在多个页面重复。
- **UI 与业务逻辑耦合**：组件中混杂了数据获取、错误处理和 UI 显示逻辑。
- **难以测试**：测试组件时必须 mock API 响应。
- **状态不一致**：多个页面修改同一数据时，其他页面无法感知。

## Goals / Non-Goals

**Goals:**
- 引入 Pinia 集中管理全局状态。
- 将 API 调用逻辑从视图层（Views）迁移到 Store 层。
- 提供统一的加载（loading）和错误处理。
- 提高组件的可复用性和可测试性。

**Non-Goals:**
- 不涉及后端 API 的任何修改。
- 不对现有的 UI 布局和视觉风格进行重新设计。
- 不引入新的第三方库（除了已有的 Pinia）。

## Decisions

- **Store 模块化**：根据业务领域划分 Store 模块：
  - `projectStore`: 管理 Git 项目相关的增删改查。
  - `reportStore`: 管理报告生成和查看。
  - `taskStore`: 管理定时任务。
  - `templateStore`: 管理提示词模板。
  - `settingStore`: 管理 AI 模型配置等设置。
- **Store 内部架构**：
  - `state`: 存储核心业务数据（如 `projects`, `currentProject`）以及通用的 `loading`, `error` 状态。
  - `actions`: 封装异步 API 调用。在 actions 中统一处理 `try-catch` 和错误消息。
  - `getters`: 处理衍生状态（如过滤后的项目列表）。
- **视图层重构策略**：
  - 使用 `setup` 语法糖和 `storeToRefs` 保持响应性。
  - 视图组件只负责：调用 store actions，绑定 store state 到模板。
- **错误处理**：Store actions 内部捕获错误，并通过 `ElMessage` 给用户反馈，同时保留抛出异常的能力以供视图层在需要时做特殊处理。

## Risks / Trade-offs

- **迁移成本**：全量重构所有视图组件需要一定时间。
  - *对策*：分阶段进行，先从核心的 `Projects.vue` 和 `Dashboard.vue` 开始。
- **代码量增加**：引入 Store 会增加一些样板代码。
  - *对策*：通过一致的 Store 模板和封装好的通用工具减少样板代码，长远来看维护成本会降低。
- **学习曲线**：对于不熟悉 Pinia 的开发者可能有一定学习成本。
  - *对策*：在 `stores/` 目录下建立清晰的示例代码。
