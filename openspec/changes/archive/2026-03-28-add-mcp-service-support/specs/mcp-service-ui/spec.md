## ADDED Requirements

### Requirement: MCP 服务管理页面

系统 SHALL 提供 MCP 服务管理页面，显示所有 MCP 服务及其状态。

#### Scenario: 查看服务列表
- **WHEN** 用户访问 MCP 管理页面
- **THEN** 系统 SHALL 显示所有 MCP 服务
- **AND** SHALL 显示服务名称、端口、启用状态
- **AND** SHALL 区分运行中和已停止的服务

### Requirement: 添加 MCP 服务

系统 SHALL 支持用户添加新的 MCP 服务配置。

#### Scenario: 添加新服务
- **WHEN** 用户点击"添加服务"按钮
- **THEN** 系统 SHALL 显示添加服务表单
- **AND** 用户 SHALL 能够填写服务名称、端口、配置参数
- **AND** 用户 SHALL 能够测试连接

### Requirement: 编辑 MCP 服务配置

系统 SHALL 支持用户编辑现有 MCP 服务的配置。

#### Scenario: 编辑配置
- **WHEN** 用户点击某个服务的"编辑"按钮
- **THEN** 系统 SHALL 显示编辑表单，预填当前配置
- **AND** 用户 SHALL 能够修改配置参数

### Requirement: 启用/禁用服务

系统 SHALL 支持用户通过 UI 启用或禁用 MCP 服务。

#### Scenario: 切换启用状态
- **WHEN** 用户点击服务的启用/禁用开关
- **THEN** 系统 SHALL 立即更新服务状态
- **AND** 如果启用 SHALL 启动服务进程
- **AND** 如果禁用 SHALL 停止服务进程

### Requirement: 显示服务状态

系统 SHALL 实时显示每个 MCP 服务的运行状态。

#### Scenario: 查看服务状态
- **WHEN** 用户在管理页面查看服务列表
- **THEN** 每个服务 SHALL 显示"运行中"或"已停止"状态
- **AND** SHALL 显示服务端口号（便于 AI 客户端配置）
