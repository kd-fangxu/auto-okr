## Context

当前 A8 工时报告保存待发功能存在问题：调用 saveOrUpdate 接口时，moduleId 字段使用了错误的值。

**当前代码流程**：
1. `_get_collaboration_info()` 从协同页面 HTML 中解析出 `summary_id`（负数，如 `-367238924631783595`）
2. `_get_cap4_create_data()` 从 createOrEdit 接口获取表单数据，其中包含 `content.moduleId`（正数，如 `17757427339820`）
3. `_build_cap4_save_entity()` 构建保存实体时，moduleId 取自 `content_data.get("moduleId", "")`，即 createOrEdit 返回的模板 ID

**问题**：保存待发时，moduleId 必须使用 `summary_id`，否则数据会保存到模板列表而非待发列表。

## Goals / Non-Goals

**Goals:**
- 修复 moduleId 取值错误，确保保存待发时数据写入正确的 moduleId

**Non-Goals:**
- 不修改 saveType=1（直接发送）的逻辑（该场景下 moduleId 含义待确认）
- 不新增功能，仅修复现有 bug

## Decisions

### 方案选择

**方案：直接使用 collab_info["summary_id"]**
- 修改 `_build_cap4_save_entity` 接收 `collab_info` 参数
- moduleId 直接取 `collab_info["summary_id"]`，不做任何 fallback

**理由**：保存待发时 moduleId 必须是 summary_id，这是确定性要求，不存在备用场景。

## Risks / Trade-offs

**风险**：无明显风险。此修改仅改变参数来源，不改变业务逻辑。

**影响范围**：仅影响 `send_report_cap4` 函数中 save_as_draft=True 的场景。