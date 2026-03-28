## ADDED Requirements

### Requirement: MCP 服务数据模型

系统 SHALL 提供 mcp_services 表存储 MCP 服务配置，包括服务标识、显示名称、描述、启用状态、端口、配置等。

#### Scenario: 创建服务配置
- **WHEN** 用户创建新的 MCP 服务配置
- **THEN** 系统 SHALL 在 mcp_services 表中插入一条记录
- **AND** SHALL 验证端口在 8090-8099 范围内
- **AND** SHALL 验证服务名称唯一

### Requirement: 获取服务列表

系统 SHALL 提供 API 获取所有 MCP 服务配置列表。

#### Scenario: 获取所有服务
- **WHEN** 前端请求 GET /api/mcp-services
- **THEN** 系统 SHALL 返回所有 MCP 服务配置
- **AND** SHALL 包含服务名称、显示名称、描述、启用状态、端口、配置

### Requirement: 更新服务配置

系统 SHALL 提供 API 更新 MCP 服务配置。

#### Scenario: 更新配置
- **WHEN** 用户修改某个 MCP 服务的配置并保存
- **THEN** 系统 SHALL 更新数据库中的配置
- **AND** SHALL 返回更新后的配置

### Requirement: 启用/禁用服务

系统 SHALL 支持动态启用或禁用 MCP 服务。

#### Scenario: 禁用服务
- **WHEN** 用户禁用某个 MCP 服务
- **THEN** 系统 SHALL 更新 enabled=0
- **AND** 管理器 SHALL 停止该服务的进程

#### Scenario: 启用服务
- **WHEN** 用户启用某个 MCP 服务
- **THEN** 系统 SHALL 更新 enabled=1
- **AND** 管理器 SHALL 启动该服务的进程

### Requirement: 删除服务配置

系统 SHALL 提供 API 删除 MCP 服务配置。

#### Scenario: 删除服务
- **WHEN** 用户删除某个 MCP 服务配置
- **THEN** 系统 SHALL 从数据库中删除该记录
- **AND** 管理器 SHALL 停止该服务的进程（如果正在运行）
