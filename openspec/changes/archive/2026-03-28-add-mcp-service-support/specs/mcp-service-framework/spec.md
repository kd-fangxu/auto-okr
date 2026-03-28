## ADDED Requirements

### Requirement: MCP 服务管理器

MCP 服务管理器 SHALL 负责管理所有 MCP 服务的生命周期，包括启动、停止、状态监控。

#### Scenario: 应用启动时自动启动已启用的 MCP 服务
- **WHEN** Electron 应用启动
- **THEN** 管理器 SHALL 读取数据库中所有 enabled=1 的 MCP 服务
- **AND** SHALL 为每个服务启动独立进程
- **AND** SHALL 使用服务配置的固定端口

#### Scenario: 应用退出时停止所有 MCP 服务
- **WHEN** Electron 应用退出
- **THEN** 管理器 SHALL 终止所有 MCP 服务进程

### Requirement: 进程隔离

每个 MCP 服务 SHALL 运行在独立进程中，一个服务的崩溃 SHALL NOT 影响其他服务。

#### Scenario: 单个服务崩溃
- **WHEN** 某个 MCP 服务进程异常退出
- **THEN** 管理器 SHALL 记录错误日志
- **AND** SHALL NOT 影响其他 MCP 服务的运行

### Requirement: 固定端口分配

MCP 服务 SHALL 使用固定端口，端口范围 SHALL 为 8090-8099。

#### Scenario: 端口被占用
- **WHEN** 启动 MCP 服务时指定端口已被占用
- **THEN** 服务 SHALL 启动失败
- **AND** 管理器 SHALL 记录错误日志

### Requirement: 配置注入

MCP 服务 SHALL 从配置文件读取配置，而非硬编码环境变量。

#### Scenario: 启动时加载配置
- **WHEN** MCP 服务进程启动
- **THEN** 服务 SHALL 从共享配置文件读取配置参数
