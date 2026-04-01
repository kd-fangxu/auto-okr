## Context

医疗智慧财务 SaaS 平台后端提供 43 个 RESTful API 接口，分属三个业务模块：
- 产品模板管理（12 个接口）
- 单位配置管理（14 个接口，含导入导出）
- 凭证识别核验（17 个接口，含文件上传、长耗时核验任务）

当前前端缺少统一的 HTTP 请求基础设施，需要从零搭建。

**约束条件：**
- 后端统一返回 `{ code, message, data }` 格式
- 认证通过 `Authorization` Header 传递 JWT Token
- 部分接口使用 `multipart/form-data` 上传文件
- 导入导出为异步任务，需要轮询状态
- 项目使用 Vue 3 + TypeScript + Vite

## Goals / Non-Goals

**Goals:**
- 建立类型安全的 API 调用层，覆盖全部 43 个接口
- 统一请求/响应拦截器，自动注入 Token、处理错误
- 标准化分页查询、文件上传、异步任务轮询的使用方式
- 提供清晰的 TypeScript 类型定义，IDE 自动补全完整

**Non-Goals:**
- 不包含 Mock 服务（后续可单独扩展）
- 不改造现有已运行的页面（仅新增 API 层，后续逐步迁移）
- 不包含 WebSocket 或 SSE 支持

## Decisions

### 1. 选择 Axios 作为基础 HTTP 库

| 方案 | 优点 | 缺点 |
|------|------|------|
| Axios | 拦截器成熟、TypeScript 支持好、社区活跃 | 体积稍大 |
| Fetch API | 原生支持、体积小 | 无拦截器、需手动超时控制 |
| ofetch | 轻量、自动解包 | 社区较小、拦截器不如 Axios 灵活 |

**决策: Axios** — 拦截器机制是核心需求，Axios 生态最成熟。

### 2. 响应体统一解包

```
后端返回: { code: 200, message: "success", data: T }
前端使用: const result: T = await api.someMethod()
```

在响应拦截器中统一解包 `data` 字段，业务代码无需关心包装结构。非 200 状态码抛出 `ApiError`。

### 3. API 按业务模块拆分

```
src/api/
├── http.ts                 # 核心客户端
├── types.ts                # 通用类型
├── modules/
│   ├── product-template.ts # 产品模板
│   ├── agency-config.ts    # 单位配置
│   └── voucher-recog.ts    # 凭证识别
└── index.ts                # 统一导出
```

每个模块文件 200-400 行，职责清晰，避免单文件过大。

### 4. 文件上传专用方法

文件上传接口单独配置：
- `timeout: 60000`（默认 10s）
- 支持 `onUploadProgress` 回调
- 自动设置 `Content-Type: multipart/form-data`

### 5. 异步任务轮询工具

导入导出等异步操作提供 `pollTaskStatus(taskId)` 工具函数：
- 默认轮询间隔 2s
- 最大轮询次数 150 次（5 分钟超时）
- 返回 Promise，resolve 时任务完成

### 6. 错误处理分层

```
┌─────────────────────────────────────┐
│  网络层错误 (AxiosError)             │  → 网络断开、超时、DNS 失败
├─────────────────────────────────────┤
│  HTTP 状态码错误 (4xx, 5xx)          │  → 401 跳转登录，403 提示权限
├─────────────────────────────────────┤
│  业务逻辑错误 (code !== 200)         │  → ElMessage 提示，返回 ApiError
└─────────────────────────────────────┘
```

## Risks / Trade-offs

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 后端返回格式变更 | 解包逻辑失效 | 统一解包逻辑集中在 http.ts，修改一处即可 |
| Token 过期未刷新 | 401 后请求全部失败 | 401 时清除本地 Token 并跳转登录页 |
| 大文件上传超时 | 上传失败 | 上传接口单独设置 60s 超时，支持进度提示 |
| 轮询接口频繁调用 | 服务器压力 | 轮询间隔 2s，最大 150 次，可配置 |
