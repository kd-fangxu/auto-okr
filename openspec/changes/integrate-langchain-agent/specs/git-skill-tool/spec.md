## ADDED Requirements

### Requirement: Git 提交记录获取

系统 SHALL 提供获取 Git 提交记录的 Tool。

#### Scenario: 获取提交记录
- **WHEN** 调用 get_git_commits Tool，传入仓库路径和数量
- **THEN** SHALL 返回提交记录列表（hash、message、author、date）

### Requirement: Git 分支列表获取

系统 SHALL 提供获取 Git 分支列表的 Tool。

#### Scenario: 获取分支列表
- **WHEN** 调用 get_git_branches Tool，传入仓库路径
- **AND** SHALL 返回当前分支和所有分支列表

### Requirement: Git 仓库状态

系统 SHALL 提供获取 Git 仓库状态的 Tool。

#### Scenario: 获取仓库状态
- **WHEN** 调用 get_git_status Tool，传入仓库路径
- **AND** SHALL 返回当前状态（modified、staged、untracked）

### Tool 定义

| Tool Name | 描述 | 参数 |
|-----------|------|------|
| get_git_commits | 获取提交记录 | path (string), limit (int, optional) |
| get_git_branches | 获取分支列表 | path (string) |
| get_git_status | 获取仓库状态 | path (string) |
