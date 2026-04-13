## 1. 修改 send_report_cap4 函数

- [x] 1.1 将 `collab_info` 参数传入 `_build_cap4_save_entity` 函数调用处

## 2. 修改 _build_cap4_save_entity 函数

- [x] 2.1 在函数签名中增加 `collab_info: Dict = None` 参数
- [x] 2.2 将 moduleId 取值从 `content_data.get("moduleId", "") or template_id` 改为 `collab_info.get("summary_id", "")`

## 3. 验证修改

- [x] 3.1 检查 save_as_draft=False 时是否也需要使用 summary_id（参考 Java 实现 line 719）