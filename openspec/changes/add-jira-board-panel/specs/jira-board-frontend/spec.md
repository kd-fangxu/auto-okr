## ADDED Requirements

### Requirement: Jira 看板页面

前端 SHALL 提供 Jira 看板页面，展示用户的 Jira 任务。

#### Scenario: 页面加载
- **WHEN** 用户导航到 `/okr/jira`
- **THEN** 自动加载默认预设查询（我的任务）的结果

#### Scenario: 预设查询切换
- **WHEN** 用户点击预设查询按钮（我的任务 / 我的 Bug / 最近更新 / Sprint）
- **THEN** 切换到对应查询并刷新任务列表

#### Scenario: 自定义 JQL
- **WHEN** 用户在 JQL 输入框输入查询语句并点击执行
- **THEN** 使用自定义 JQL 查询并刷新任务列表

#### Scenario: 任务列表展示
- **WHEN** 查询结果返回
- **THEN** 以 Element Plus Table 展示：任务 Key、类型、摘要、状态、优先级、经办人、更新时间

#### Scenario: 空状态
- **WHEN** 查询无结果
- **THEN** 显示空状态提示

#### Scenario: 加载状态
- **WHEN** 正在请求数据
- **THEN** 显示加载动画

### Requirement: Jira 配置区域

前端 SHALL 在设置页面提供 Jira 配置表单。

#### Scenario: 配置表单
- **WHEN** 用户进入设置页面
- **THEN** 显示 Jira 配置区域（URL、用户名、密码）

#### Scenario: 测试连接
- **WHEN** 用户点击「测试连接」
- **THEN** 显示连接测试结果（成功/失败）

#### Scenario: 保存配置
- **WHEN** 用户点击保存
- **THEN** 调用 API 保存配置并显示提示
