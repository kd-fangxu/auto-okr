## ADDED Requirements

### Requirement: A8 配置管理

用户 SHALL 能够在设置页面配置 A8 连接信息并测试连接。

#### Scenario: 保存 A8 配置
- **WHEN** 用户在设置页面填写 A8 URL、用户名、密码并点击保存
- **THEN** 配置存储到 settings 表，key 为 `a8_config`

#### Scenario: 测试 A8 连接
- **WHEN** 用户点击「测试连接」按钮
- **THEN** 后端尝试登录 A8，返回成功/失败状态

#### Scenario: 获取 A8 配置
- **WHEN** 前端请求 `GET /api/a8/config`
- **THEN** 返回配置信息，密码字段脱敏显示

### Requirement: A8 工时模板获取

用户 SHALL 能够获取 A8 系统中的工时模板列表。

#### Scenario: 获取模板列表
- **WHEN** 用户进入 A8 提交页面
- **THEN** 后端返回当前用户可用的工时模板列表

### Requirement: A8 工时提交

用户 SHALL 能够将周报/月报提交到 A8 系统。

#### Scenario: 提交工时报告
- **WHEN** 用户选择多份报告并点击提交到 A8
- **THEN** 后端按日期+任务类型聚合工时，构造 A8 表单并提交

#### Scenario: 保存工时草稿
- **WHEN** 用户点击「存草稿」
- **THEN** 后端保存工时为草稿状态，不发送审批流

#### Scenario: 无配置时提交
- **WHEN** 用户未配置 A8 就尝试提交
- **THEN** 返回错误提示需要先配置 A8

#### Scenario: 提交预览
- **WHEN** 前端请求提交预览
- **THEN** 后端返回工时汇总（总工时、条目数、日期范围）

### Requirement: A8 批量审批

用户 SHALL 能够批量审批工时待办事项。

#### Scenario: 批量审批待办
- **WHEN** 用户点击「批量审批」
- **THEN** 后端获取当前用户的工时待办列表并全部审批

### Requirement: 工时聚合规则

工时提交时 SHALL 按以下规则聚合。

#### Scenario: 按日期和任务类型聚合
- **WHEN** 多条工时明细具有相同的日期和任务类型
- **THEN** 合并为一条 A8 工时条目，描述合并显示

#### Scenario: Jira Issue 关联
- **WHEN** 工时明细包含 Jira Issue Code
- **THEN** A8 工时描述中包含 `[JIRA-XXX]` 前缀
