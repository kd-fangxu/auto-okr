## ADDED Requirements

### Requirement: HTTP 客户端 SHALL 提供统一的请求方法封装

系统 SHALL 基于 Axios 提供封装后的 HTTP 客户端，支持 GET、POST、PUT、DELETE 等标准 HTTP 方法，并自动处理请求和响应拦截。

#### Scenario: 发送 GET 请求
- **WHEN** 调用 `http.get<T>('/api/path')`
- **THEN** 返回解包后的 `T` 类型数据，无需手动访问 `res.data.data`

#### Scenario: 发送 POST 请求
- **WHEN** 调用 `http.post<T>('/api/path', payload)`
- **THEN** 自动设置 `Content-Type: application/json` 并返回解包后的 `T` 类型数据

### Requirement: 请求拦截器 SHALL 自动注入 JWT Token

系统 SHALL 在每个请求的 Header 中添加 `Authorization: Bearer <token>`，Token 从本地存储读取。

#### Scenario: Token 存在时自动注入
- **WHEN** 本地存储中存在有效 Token
- **THEN** 请求 Header 包含 `Authorization: Bearer <token>`

#### Scenario: Token 不存在时不注入
- **WHEN** 本地存储中无 Token
- **THEN** 请求不携带 Authorization Header，正常发送

### Requirement: 响应拦截器 SHALL 统一解包并处理错误

系统 SHALL 在响应拦截器中解包 `{ code, message, data }` 格式，仅返回 `data` 字段。当 `code !== 200` 时抛出 `ApiError`。

#### Scenario: 成功响应解包
- **WHEN** 后端返回 `{ code: 200, message: "success", data: { id: 1 } }`
- **THEN** 调用方收到 `{ id: 1 }`

#### Scenario: 业务错误抛出 ApiError
- **WHEN** 后端返回 `{ code: 400, message: "参数错误", data: null }`
- **THEN** 抛出 `ApiError`，包含错误码 400 和错误信息 "参数错误"

### Requirement: 401 错误 SHALL 清除 Token 并跳转登录

系统 SHALL 在收到 HTTP 401 响应时清除本地 Token，并重定向到登录页面。

#### Scenario: Token 过期处理
- **WHEN** 收到 401 响应
- **THEN** 清除本地 Token 并跳转至登录页

### Requirement: 文件上传 SHALL 支持独立超时和进度回调

系统 SHALL 提供专用上传方法，超时设为 60 秒，支持 `onUploadProgress` 回调。

#### Scenario: 单文件上传
- **WHEN** 调用 `http.upload('/api/upload', file, { onUploadProgress })`
- **THEN** 使用 60s 超时，multipart/form-data 格式，触发进度回调

#### Scenario: 多文件合并上传
- **WHEN** 调用 `http.upload('/api/mergeUpload', files[], { fileName })`
- **THEN** 将多个文件合并后上传，使用 60s 超时

### Requirement: HTTP 客户端 SHALL 支持可配置的基础 URL 和超时

系统 SHALL 允许配置 `baseURL` 和默认 `timeout`，默认超时为 10 秒。

#### Scenario: 配置基础 URL
- **WHEN** 创建客户端时传入 `baseURL: 'https://api.example.com'`
- **THEN** 所有相对路径请求自动拼接该基础 URL

#### Scenario: 请求超时
- **WHEN** 请求超过 10 秒未响应
- **THEN** 抛出超时错误
