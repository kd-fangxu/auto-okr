## ADDED Requirements

### Requirement: 集中式状态管理
系统必须使用 Pinia 建立集中式的状态管理架构，将应用状态（State）从视图组件中分离出来。

#### Scenario: 状态同步
- **WHEN** 在一个视图组件中通过 Store Action 修改了数据（例如添加了一个新项目）
- **THEN** 所有订阅该 Store 的视图组件都必须自动更新以反映最新状态

### Requirement: 模块化 Store 设计
系统必须根据业务领域（如项目、报告、任务、模板、设置）将 Store 划分为独立的模块。

#### Scenario: 独立加载
- **WHEN** 应用启动或切换路由时
- **THEN** 系统能够按需加载对应的 Store 模块，且各模块之间的状态互不干扰

### Requirement: 统一的状态追踪
Store 必须提供 `loading` 和 `error` 状态，用于追踪异步操作的执行情况。

#### Scenario: 加载反馈
- **WHEN** Store Action 开始执行异步 API 调用
- **THEN** 对应的 `loading` 状态必须变为 `true`，视图层可以根据此状态显示加载动画
