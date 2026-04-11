## Why

当前 A8 工时配置中 `template_id` 和 `right_id` 是硬编码在配置中的。实际上：
- `template_id` 应该在用户提交工时时，从 A8 系统动态加载模板列表，让用户单选
- `right_id` 是业务接口返回的动态值，不应存储在配置中

这样可以避免用户手动查找和配置这些技术参数，提升用户体验。

## What Changes

1. **移除 Settings 中的 template_id 和 right_id 配置项**
   - 前端 Settings.vue 移除 template_id 和 right_id 表单项
   - 后端 A8Config 移除 template_id 和 right_id 字段
   - A8ConfigRequest 同步移除这两个字段

2. **新增动态模板加载 API**
   - 前端在提交工时前调用 `/a8/templates` 获取用户可用的模板列表
   - 用户在提交表单中单选模板
   - 提交时传递选中的 template_id

3. **后端动态获取 right_id**
   - 在 `send_report_cap4` 或相关方法中，从 A8 业务接口响应中提取 right_id
   - 不再依赖配置文件中的 right_id

4. **前端提交表单调整**
   - 提交表单增加模板选择下拉框
   - 加载模板列表 API

## Capabilities

### New Capabilities

- `a8-dynamic-template-selection`: 在提交工时时动态从 A8 系统加载模板列表供用户选择，不再需要预先配置模板 ID

### Modified Capabilities

- `a8-submit`: A8 提交功能需要支持动态传入 template_id，并从业务接口响应中提取 right_id，不再使用硬编码配置

## Impact

- **前端**: `Settings.vue` 移除模板配置项；提交工时表单增加模板选择
- **后端**: `A8Config`/`A8ConfigRequest` 移除 template_id/right_id 字段；`a8_service.py` 的提交逻辑需要从响应中提取 right_id
- **API**: `/a8/config` 返回结构变化；`/a8/submit` 请求结构增加 template_id
