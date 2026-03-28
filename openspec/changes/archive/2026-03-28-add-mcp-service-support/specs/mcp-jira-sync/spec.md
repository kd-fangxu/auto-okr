## ADDED Requirements

### Requirement: HTTP 传输支持

jira-sync MCP 服务 SHALL 支持 HTTP 传输，而非仅支持 Stdio。

#### Scenario: HTTP 模式启动
- **WHEN** 服务启动时指定 HTTP 端口
- **THEN** 服务 SHALL 使用 HttpServerTransport
- **AND** SHALL 在指定端口监听 HTTP 请求

### Requirement: 动态配置支持

jira-sync SHALL 支持从配置文件读取配置，而非仅从环境变量。

#### Scenario: 读取配置文件
- **WHEN** jira-sync 服务启动
- **THEN** 服务 SHALL 从共享配置文件读取 JIRA_API_URL
- **AND** SHALL 读取 JIRA_TOKEN
- **AND** SHALL 读取 TORNA_API_URL
- **AND** SHALL 读取 TORNA_TOKEN

### Requirement: Jira Issues 工具

jira-sync SHALL 提供 getJiraIssues 工具获取当前用户的 Jira 问题列表。

#### Scenario: 获取 Jira 问题
- **WHEN** AI 客户端调用 getJiraIssues 工具
- **THEN** 服务 SHALL 调用 Jira API 获取问题列表
- **AND** SHALL 返回问题 key 和 summary

### Requirement: Torna API 工具

jira-sync SHALL 提供 getTornaApi 工具根据接口 ID 获取 Torna 接口信息。

#### Scenario: 获取 Torna API
- **WHEN** AI 客户端调用 getTornaApi 工具，传入接口 ID
- **THEN** 服务 SHALL 调用 Torna API 获取接口详情
- **AND** SHALL 返回接口名称、URL、HTTP 方法、参数等信息

### Requirement: 配置参数

jira-sync 服务 SHALL 支持以下配置参数：

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| JIRA_API_URL | string | 是 | Jira API 地址 |
| JIRA_TOKEN | string | 是 | Jira Cookie 认证 |
| TORNA_API_URL | string | 是 | Torna API 地址 |
| TORNA_TOKEN | string | 是 | Torna Bearer Token |
