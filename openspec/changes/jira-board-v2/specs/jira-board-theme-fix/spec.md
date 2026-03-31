## ADDED Requirements

### Requirement: Key 列点击跳转与行点击分离

系统 SHALL 将 Key 列的链接点击与数据行的点击事件分离，Key 点击在新窗口打开 Jira 页面，行点击仅选中当前行不做跳转。

#### Scenario: 点击 Key 链接打开 Jira 页面
- **WHEN** 用户点击表格中某行的 Key 列链接（如 ZHBZ-4069）
- **THEN** 浏览器在新标签页打开该 issue 的 Jira 页面
- **AND** 行的 click 事件不触发

#### Scenario: 点击数据行其他区域仅选中
- **WHEN** 用户点击表格中某行的非 Key 区域（摘要、状态等）
- **THEN** 该行被高亮选中
- **AND** 不触发任何页面跳转

### Requirement: 暗黑模式行选中高亮

系统 SHALL 在暗黑主题下提供清晰可辨的行选中高亮效果，确保选中行与未选中行有足够对比度。

#### Scenario: 选中行在暗黑模式下可见
- **WHEN** 用户点击某行数据
- **THEN** 选中行背景变为半透明蓝色（rgba(88, 166, 255, 0.12)）
- **AND** 选中行左侧显示 3px 蓝色边框
- **AND** 选中行文字颜色不变，保持可读性

#### Scenario: 切换选中行
- **WHEN** 用户点击另一行
- **THEN** 前一行取消高亮，新行获得高亮效果
