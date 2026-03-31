## ADDED Requirements

### Requirement: 表格列排序

系统 SHALL 支持按更新时间、创建时间、优先级列进行升序/降序排序。

#### Scenario: 按更新时间降序
- **WHEN** 用户点击「更新时间」列头
- **THEN** 表格按更新时间降序排列（最新在前）
- **AND** 列头显示排序图标

#### Scenario: 切换排序方向
- **WHEN** 用户再次点击已排序的「更新时间」列头
- **THEN** 排序方向切换为升序

#### Scenario: 按优先级排序
- **WHEN** 用户点击「优先级」列头
- **THEN** 表格按优先级排序（紧急 > 高 > 中 > 低）

### Requirement: 多选与批量状态变更

系统 SHALL 支持表格行多选，并提供批量状态变更操作。

#### Scenario: 选择多行
- **WHEN** 用户勾选表格中的复选框选中 3 行
- **THEN** 表格顶部显示「已选 3 条」提示
- **AND** 显示「批量操作」按钮

#### Scenario: 批量状态变更
- **WHEN** 用户选中多行后点击「批量操作 → 变更为 开发中」
- **THEN** 系统弹出确认对话框
- **WHEN** 用户确认
- **THEN** 所有选中 issue 的状态变更为「开发中」
- **AND** 列表自动刷新
- **AND** 选中状态清空

#### Scenario: 批量操作失败处理
- **WHEN** 批量变更中有部分 issue 变更失败
- **THEN** 系统提示成功和失败的数量
- **AND** 列表刷新显示最新状态

### Requirement: 列显示控制

系统 SHALL 允许用户通过下拉菜单勾选显示或隐藏表格列。

#### Scenario: 隐藏列
- **WHEN** 用户取消勾选「优先级」列
- **THEN** 表格中「优先级」列消失
- **AND** 其余列自动填充空间

#### Scenario: 恢复显示列
- **WHEN** 用户重新勾选「优先级」列
- **THEN** 「优先级」列恢复显示

### Requirement: CSV 导出

系统 SHALL 支持将当前表格数据导出为 CSV 文件。

#### Scenario: 导出 CSV
- **WHEN** 用户点击「导出 CSV」按钮
- **THEN** 浏览器下载一个 CSV 文件，包含当前表格所有列的数据
- **AND** 文件名格式为 `jira-export-YYYY-MM-DD.csv`

#### Scenario: 导出筛选后的数据
- **WHEN** 用户设置了筛选条件后点击「导出 CSV」
- **THEN** 导出的 CSV 仅包含筛选后可见的数据
