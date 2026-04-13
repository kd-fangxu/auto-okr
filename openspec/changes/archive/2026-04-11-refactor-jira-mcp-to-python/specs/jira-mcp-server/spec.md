## ADDED Requirements

### Requirement: MCP Server 启动

MCP Server SHALL 通过 stdio 协议与客户端通信。

#### Scenario: Server 启动
- **WHEN** MCP Client 连接 server
- **THEN** Server 返回可用工具列表

### Requirement: get_issues 工具

get_issues SHALL 支持自定义 JQL 查询或使用预设查询。

#### Scenario: 自定义 JQL 查询
- **WHEN** 调用 get_issues 并传入 jql 参数
- **THEN** 返回符合 JQL 条件的 Jira issues

#### Scenario: 使用预设查询
- **WHEN** 调用 get_issues 并传入 query_name 参数
- **THEN** 从 config/queries.yaml 加载对应查询并执行

#### Scenario: 无参数调用
- **WHEN** 调用 get_issues 不带任何参数
- **THEN** 返回错误提示需要提供 jql 或 query_name

### Requirement: get_projects 工具

get_projects SHALL 返回当前用户可访问的 Jira 项目列表。

#### Scenario: 获取项目列表
- **WHEN** 调用 get_projects
- **THEN** 返回项目 key、name、id 列表

### Requirement: list_saved_queries 工具

list_saved_queries SHALL 返回预设查询列表。

#### Scenario: 列出预设查询
- **WHEN** 调用 list_saved_queries
- **THEN** 返回 config/queries.yaml 中所有查询的名称和描述

### Requirement: ping 工具

ping SHALL 返回服务健康状态。

#### Scenario: 健康检查
- **WHEN** 调用 ping
- **THEN** 返回 "pong"

## REMOVED Requirements

### Requirement: Notion 同步功能
**Reason**: 用户不需要 Notion 集成
**Migration**: 已移除相关代码
