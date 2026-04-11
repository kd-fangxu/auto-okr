## ADDED Requirements

### Requirement: A8 模板动态加载与选择

系统 SHALL 在用户提交工时前，从 A8 系统动态加载用户可见的模板列表，并在提交表单中展示供用户单选。

#### Scenario: 加载模板列表成功
- **WHEN** 用户打开提交工时表单
- **THEN** 系统调用 `/a8/templates` API 获取用户可见的 A8 模板列表
- **AND** 表单中的模板下拉框显示加载到的模板选项

#### Scenario: 模板列表为空
- **WHEN** 用户打开提交工时表单且 A8 账号下没有可用模板
- **THEN** 系统显示提示「当前账号下未找到可用模板，请联系管理员」
- **AND** 提交按钮禁用

#### Scenario: 用户选择模板并提交
- **WHEN** 用户从下拉框选择模板后点击提交
- **THEN** 系统将选中的 template_id 传递到后端 `/a8/submit` API

#### Scenario: 加载模板列表失败
- **WHEN** 调用 `/a8/templates` API 失败
- **THEN** 系统显示错误提示
- **AND** 允许用户重试

### Requirement: A8 right_id 动态获取

系统 SHALL 在提交工时过程中，从 A8 业务接口响应中动态获取 right_id，不再使用硬编码或配置值。

#### Scenario: 提交时动态获取 right_id
- **WHEN** 系统调用 A8 cap4 接口提交工时
- **THEN** 系统从接口响应的 views 数组首元素中提取 rightId
- **AND** 使用提取到的 rightId 完成后续提交流程

#### Scenario: right_id 获取失败时的处理
- **WHEN** 接口响应中无法获取有效的 right_id
- **THEN** 系统使用空字符串作为 fallback
- **AND** 记录警告日志

### Requirement: A8 配置项精简

系统 SHALL 从 A8 配置中移除 template_id 和 right_id 两个配置项。

#### Scenario: Settings 页面不显示模板配置
- **WHEN** 用户访问 A8 设置页面
- **THEN** 页面不再显示「模板 ID」和「Right ID」输入框

#### Scenario: 保存配置时不包含已移除字段
- **WHEN** 用户保存 A8 配置
- **THEN** 配置数据中不包含 template_id 和 right_id 字段
- **AND** 已有的旧配置数据中这两个字段被忽略

## REMOVED Requirements

### Requirement: A8 配置中的 template_id 字段

**Reason**: 该字段不再需要在配置中预存，改为提交时动态选择
**Migration**: 用户在提交工时表单中选择模板

### Requirement: A8 配置中的 right_id 字段

**Reason**: 该字段是业务接口返回的动态值，无法预先配置
**Migration**: 系统自动从接口响应中提取
