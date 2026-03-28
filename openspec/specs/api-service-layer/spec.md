## ADDED Requirements

### Requirement: API 调用解耦
所有视图层（Views）组件必须禁止直接引用 `api/index.ts` 进行异步操作。所有的 API 调用必须封装在 Store Actions 中。

#### Scenario: 视图组件获取数据
- **WHEN** 视图组件需要从后端 API 获取数据（如项目列表）
- **THEN** 视图组件必须调用 Store 的对应 Action，而不是直接使用 Axios 调用 API

### Requirement: 标准化 API 响应处理
Store Actions 必须统一处理 API 响应的错误。

#### Scenario: API 调用失败
- **WHEN** 后端 API 返回错误（如 4xx 或 5xx 状态码）
- **THEN** Store Action 必须捕获该异常，并将错误信息存入 Store 的 `error` 状态，同时通过 `ElMessage` 给用户提示

### Requirement: 加载状态自动切换
Store Actions 必须在执行异步请求的前后自动切换 `loading` 状态。

#### Scenario: 异步操作完成
- **WHEN** API 调用成功或失败返回
- **THEN** Store 中的 `loading` 状态必须被重置为 `false`
