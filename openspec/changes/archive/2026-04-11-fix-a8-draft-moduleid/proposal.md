## Why

当前 A8 系统保存待发（saveType=5）接口调用成功，但数据错误地保存到了"模板"列表而非"待发"列表。根本原因是 `moduleId` 字段错误地使用了 `createOrEdit` 返回的模板 moduleId，而应该使用协同信息中的 `summaryId`。

## What Changes

- 修改 `send_report_cap4` 函数，将 `collab_info` 传入 `_build_cap4_save_entity`
- 修改 `_build_cap4_save_entity` 函数签名，增加 `collab_info` 参数
- 修改 moduleId 取值逻辑：`module_id = collab_info.get("summary_id", "")`

## Capabilities

### New Capabilities
无。此变更是现有功能的 bug 修复，不引入新能力。

### Modified Capabilities
无。此变更不修改需求规格，仅修复实现错误。

## Impact

- 涉及代码：`backend/app/services/a8_service.py`
- 影响功能：A8 工时报告保存待发功能