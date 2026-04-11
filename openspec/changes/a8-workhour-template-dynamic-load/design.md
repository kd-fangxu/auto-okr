## Context

当前 A8 工时系统配置中，`template_id`（模板 ID）和 `right_id` 需要用户在 Settings 页面手动配置。这些值是 A8 系统的技术参数，普通用户难以理解其含义和来源。

实际情况：
- `template_id` 可通过 A8 的 `get_user_template_list` API 获取用户可见的模板列表
- `right_id` 是 cap4 业务接口返回的动态值，每次请求可能不同

## Goals / Non-Goals

**Goals:**
- 移除前端 Settings 中的 template_id 和 right_id 配置项
- 用户提交工时时，从 A8 系统动态加载可用模板列表供选择
- right_id 从业务接口响应中动态获取，不再硬编码

**Non-Goals:**
- 不修改 A8 登录和 cookie 管理逻辑
- 不修改 AI 自动补全功能
- 不修改批量审批功能

## Decisions

### 1. 模板选择时机：提交时而非配置时

**决定**: 在提交工时的表单中让用户选择模板，而不是在 Settings 中预配置。

**理由**:
- A8 模板列表与用户账号绑定，提交时动态获取确保拿到最新列表
- 用户只需要选择自己可见的模板，无需理解模板 ID 的技术含义
- 减少配置项，降低用户心智负担

**替代方案考虑**:
- 在 Settings 测试连接后自动加载模板并保存 → 用户切换账号后需要重新配置

### 2. right_id 获取方式：从 views 数组首元素获取

**决定**: 在 `send_report_cap4` 或 `_get_create_detail_by_template_id` 响应中，从返回的 `views[0].rightId` 提取。

**理由**:
- 现有代码已有此逻辑（line 564-566），只是之前使用的是传入的 `self.right_id`
- 无需额外 API 调用，直接复用已有请求的响应

**替代方案考虑**:
- 单独调用接口获取 right_id → 增加一次网络请求，必要性不大

### 3. 前端状态管理：模板列表存储在提交表单的 localState

**决定**: 提交表单组件内通过 API 调用获取模板列表，不新增全局 store。

**理由**:
- 模板列表仅在提交场景需要，全局状态不必要
- 避免 store 污染，保持简单
- 每次提交时从 A8 系统实时获取，确保模板列表最新
- 不做缓存简化实现

### 4. 模板默认选中

**决定**: 如果用户之前配置过 template_id，提交时可默认选中该模板。

**理由**:
- 提供更好的用户体验，用户无需每次重新选择
- 模板列表按名称展示，用户容易识别

**替代方案考虑**:
- 不默认选中 → 用户每次需重新选择，增加操作步骤

## Risks / Trade-offs

[Risk] 用户未登录 A8 导致模板加载失败
→ Mitigation: 提交前检查 A8 配置，如未配置则提示用户先配置

[Risk] 模板列表为空（用户无可用模板）
→ Mitigation: 显示友好提示「当前账号下未找到可用模板，请联系管理员」

[Risk] right_id 获取失败导致提交失败
→ Mitigation: 保留 fallback 逻辑，使用默认值或从错误信息中提取

## Migration Plan

1. **后端改动**:
   - 移除 A8Config/A8ConfigRequest 中的 template_id、right_id 字段
   - 修改 send_report_cap4 方法，从响应中提取 right_id

2. **前端改动**:
   - Settings.vue 移除 template_id、right_id 表单项
   - 提交表单增加模板选择下拉框（调用 /a8/templates 获取列表）
   - A8SubmitRequest 增加 template_id 字段

3. **数据迁移**:
   - 数据库 settings 表中的 a8_config JSON 无需迁移，老数据自动忽略已删除字段

## Open Questions

（已解决）
1. 是否需要缓存模板列表？→ 否，每次从 A8 系统获取
2. 是否默认选中之前配置的模板？→ 是，如果用户之前配置过，则默认选中
