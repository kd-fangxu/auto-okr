## Why

当前前端架构将业务逻辑（API 调用、状态管理）直接耦合在 Vue 视图组件中。这导致组件难以测试、复用和维护。随着项目的扩展，需要引入集中式的状态管理（Pinia），将 UI 与数据获取及状态逻辑解耦，提高代码的健壮性和可读性。

## What Changes

- **引入 Pinia 状态管理**：为 `projects`、`reports`、`tasks`、`templates` 和 `settings` 等核心实体创建专用的 Pinia store。
- **业务逻辑下沉**：将视图组件（如 `Projects.vue`, `Dashboard.vue` 等）中的 API 调用逻辑迁移到对应的 store 中。
- **标准化状态处理**：在 store 中统一处理加载状态（loading）、错误处理和数据持久化逻辑。
- **视图层重构**：修改视图组件，使其通过 store 访问数据和触发动作，而不是直接调用 `api` 模块。

## Capabilities

### New Capabilities
- `pinia-store-architecture`: 使用 Pinia 建立集中式状态管理架构。
- `api-service-layer`: 将 API 调用从 UI 组件中解耦，建立统一的服务/状态层。

### Modified Capabilities
<!-- 无现有规格变更 -->

## Impact

- `frontend/src/views/` 下的所有视图组件。
- 新增 `frontend/src/stores/` 目录。
- `frontend/src/main.ts` 需要注册 Pinia。
- 可能影响 `frontend/src/api/index.ts` 的调用方式。
