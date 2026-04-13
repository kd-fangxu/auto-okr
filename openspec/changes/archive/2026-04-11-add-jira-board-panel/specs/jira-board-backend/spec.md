## ADDED Requirements

### Requirement: Jira 配置管理

用户 SHALL 能够在设置页面配置 Jira 连接信息并测试连接。

#### Scenario: 保存 Jira 配置
- **WHEN** 用户在设置页面填写 Jira URL、用户名、密码并点击保存
- **THEN** 配置存储到 settings 表，key 为 `jira_config`

#### Scenario: 测试 Jira 连接
- **WHEN** 用户点击「测试连接」按钮
- **THEN** 后端使用配置尝试登录 Jira，返回成功/失败状态

#### Scenario: 获取 Jira 配置
- **WHEN** 前端请求 `GET /api/jira/config`
- **THEN** 返回配置信息，密码字段脱敏显示

### Requirement: Jira 任务查询

用户 SHALL 能够通过预设查询或自定义 JQL 查询 Jira issues。

#### Scenario: 使用预设查询
- **WHEN** 用户选择预设查询（如"我的任务"）
- **THEN** 后端加载对应 JQL，调用 Jira API 返回 issues

#### Scenario: 使用自定义 JQL
- **WHEN** 用户输入自定义 JQL 并执行查询
- **THEN** 后端使用该 JQL 调用 Jira API 返回 issues

#### Scenario: 无配置时查询
- **WHEN** 用户未配置 Jira 就尝试查询
- **THEN** 返回错误提示需要先配置 Jira

### Requirement: Jira 看板展示

用户 SHALL 能够在 Jira 看板页面查看任务列表。

#### Scenario: 查看任务列表
- **WHEN** 用户进入 Jira 看板页面
- **THEN** 默认加载"当前用户分配的问题"并以表格形式展示

#### Scenario: 切换预设查询
- **WHEN** 用户点击不同的预设查询按钮
- **THEN** 重新加载对应查询结果

#### Scenario: 查看任务详情
- **WHEN** 任务列表展示
- **THEN** 显示 key、类型图标、摘要、状态、优先级、经办人、更新时间

### Requirement: Jira 项目列表

用户 SHALL 能够查看可访问的 Jira 项目列表。

#### Scenario: 获取项目列表
- **WHEN** 前端请求 `GET /api/jira/projects`
- **THEN** 返回当前用户可访问的项目 key、name、id
