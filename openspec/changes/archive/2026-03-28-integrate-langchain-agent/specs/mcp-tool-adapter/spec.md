## ADDED Requirements

### Requirement: MCP 服务到 LangChain Tool 适配器

系统 SHALL 提供将 MCP 服务转换为 LangChain Tool 的适配器。

#### Scenario: 创建 MCP Tool
- **WHEN** 调用适配器，传入 MCP 服务配置
- **THEN** SHALL 返回可执行的 LangChain Tool

### Requirement: MCP Tool 执行

MCP Tool SHALL 通过子进程与 MCP 服务通信。

#### Scenario: 调用 MCP Tool
- **WHEN** Agent 调用 MCP Tool
- **AND** 输入参数传递给 MCP 服务
- **THEN** SHALL 返回 MCP 服务的输出结果

### Tool 定义

| Tool Name | 描述 | 参数 |
|-----------|------|------|
| jira_issues | 获取 Jira 问题列表 | 无 |
| torna_api | 获取 Torna 接口详情 | id (string) |
| echo | 回显测试 | message (string) |
| ping | 健康检查 | 无 |
