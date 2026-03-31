## ADDED Requirements

### Requirement: 侧边栏菜单分组

侧边栏 SHALL 按照功能模块进行分组显示。

#### Scenario: 菜单显示
- **WHEN** 用户打开应用
- **THEN** 侧边栏 SHALL 按分组显示菜单项
- **AND** 每组有对应的分组名称

### Requirement: 项目管理分组

项目管理 SHALL 作为独立分组显示在侧边栏顶部。

#### Scenario: 项目管理入口
- **WHEN** 用户点击"项目管理"
- **THEN** SHALL 跳转至项目列表页面

### Requirement: auto-okr 模块分组

auto-okr 相关功能 SHALL 作为独立分组显示。

#### Scenario: auto-okr 模块菜单
- **WHEN** 用户展开 auto-okr 分组
- **THEN** SHALL 显示：概览、报告、模板、任务、MCP 服务

### Requirement: auto-gen 模块预留

auto-gen 模块 SHALL 作为预留分组显示。

#### Scenario: auto-gen 模块入口
- **WHEN** 用户展开 auto-gen 分组
- **THEN** SHALL 显示"即将上线"提示或占位页面

### 菜单结构

| 分组 | 菜单项 | 路径 |
|------|--------|------|
| 项目管理 | 项目列表 | /projects |
| auto-okr | 概览 | /okr/overview |
| auto-okr | 报告 | /okr/reports |
| auto-okr | 模板 | /okr/templates |
| auto-okr | 任务 | /okr/tasks |
| auto-okr | MCP 服务 | /okr/mcp-services |
| auto-gen | 文档生成 | /gen/docs (预留) |
| auto-gen | Bug 修复 | /gen/bugs (预留) |
