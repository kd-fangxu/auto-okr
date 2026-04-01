## ADDED Requirements

### Requirement: 单位配置 API SHALL 提供配置查询和管理接口

系统 SHALL 提供单位配置的列表查询、详情查询、业务范围树、配置项查询等接口，覆盖 14 个后端接口。

#### Scenario: 查询单位配置列表
- **WHEN** 调用 `agencyConfig.list(queryDTO)`
- **THEN** 返回分页的单位配置列表 `PageAgencyConfigVO`

#### Scenario: 查询业务范围树
- **WHEN** 调用 `agencyConfig.businessRangeTree()`
- **THEN** 返回树形结构的业务范围数据

#### Scenario: 查询配置项
- **WHEN** 调用 `agencyConfig.getConfigItem(configId)`
- **THEN** 返回指定单位的配置项详情

### Requirement: 单位配置 API SHALL 提供导入导出功能

系统 SHALL 提供单位配置的导入、导出（全量/按模块）、初始化、导入状态查询等接口。

#### Scenario: 导出全部配置
- **WHEN** 调用 `agencyConfig.exportAll(agencyId)`
- **THEN** 触发导出任务，返回文件下载

#### Scenario: 导入配置
- **WHEN** 调用 `agencyConfig.importConfig(file, { conflictOpt, userId, ... })`
- **THEN** 上传文件并返回导入任务 ID `taskId`

#### Scenario: 查询导入状态
- **WHEN** 调用 `agencyConfig.getImportStatus(taskId)`
- **THEN** 返回导入任务状态（处理中/完成/失败）

#### Scenario: 初始化模块配置
- **WHEN** 调用 `agencyConfig.initModule(agencyId, moduleId)`
- **THEN** 初始化指定单位的指定模块配置

### Requirement: 单位配置 API SHALL 提供实施人员管理

系统 SHALL 提供实施人员的保存接口。

#### Scenario: 保存实施人员
- **WHEN** 调用 `agencyConfig.saveOptUser(agencyId, optUser)`
- **THEN** 发送 POST 请求保存实施人员信息
