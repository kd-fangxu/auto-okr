## ADDED Requirements

### Requirement: 状态筛选

系统 SHALL 提供按 issue 状态多选筛选的能力，用户可选择一个或多个状态进行过滤。

#### Scenario: 单选状态筛选
- **WHEN** 用户在状态筛选器中选择「开发中」
- **THEN** 表格仅显示状态为「开发中」的 issue

#### Scenario: 多选状态筛选
- **WHEN** 用户在状态筛选器中选择「新增」和「开发中」
- **THEN** 表格显示状态为「新增」或「开发中」的 issue

#### Scenario: 清除状态筛选
- **WHEN** 用户清空状态筛选器
- **THEN** 表格恢复显示所有状态的 issue

### Requirement: 类型筛选

系统 SHALL 提供按 issue 类型多选筛选的能力。

#### Scenario: 按类型筛选
- **WHEN** 用户在类型筛选器中选择「BUG及数据问题」
- **THEN** 表格仅显示类型为 Bug 的 issue

### Requirement: 时间范围筛选

系统 SHALL 提供按更新时间和创建时间范围筛选的能力，支持快捷选项和自定义范围。

#### Scenario: 快捷时间筛选
- **WHEN** 用户选择「最近 7 天」更新时间
- **THEN** 表格仅显示 7 天内更新过的 issue

#### Scenario: 自定义时间范围
- **WHEN** 用户通过日期选择器选择 2026-03-01 到 2026-03-15 的更新时间范围
- **THEN** 表格仅显示该时间范围内更新过的 issue

### Requirement: 项目筛选

系统 SHALL 从当前 issue 数据中提取去重的项目列表，提供项目下拉筛选。

#### Scenario: 按项目筛选
- **WHEN** 用户在项目筛选器中选择「ZHBZ」
- **THEN** 表格仅显示 ZHBZ 项目的 issue

### Requirement: 经办人筛选

系统 SHALL 提供经办人下拉筛选，从当前数据中提取去重的经办人列表。

#### Scenario: 按经办人筛选
- **WHEN** 用户在经办人筛选器中选择「巩芳旭」
- **THEN** 表格仅显示经办人为巩芳旭的 issue

### Requirement: 筛选条件组合

系统 SHALL 支持多个筛选维度同时生效，各条件之间为 AND 关系。

#### Scenario: 组合筛选
- **WHEN** 用户选择状态「开发中」+ 类型「BUG及数据问题」+ 时间「最近 7 天」
- **THEN** 表格仅显示同时满足以上三个条件的 issue

### Requirement: 筛选状态持久化

系统 SHALL 将用户的筛选条件保存到 localStorage，页面刷新后恢复。

#### Scenario: 刷新后恢复筛选
- **WHEN** 用户设置了筛选条件后刷新页面
- **THEN** 页面加载后自动恢复之前的筛选条件并执行查询
