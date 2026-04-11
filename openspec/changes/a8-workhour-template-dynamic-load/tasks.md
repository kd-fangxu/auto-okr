## 1. 后端配置调整

- [x] 1.1 从 `A8Config` 模型移除 `template_id` 和 `right_id` 字段
- [x] 1.2 从 `A8ConfigRequest` 请求模型移除 `template_id` 和 `right_id` 字段
- [x] 1.3 移除 `A8Config` 类中的默认值常量 `A8_SYSTEM_TEMPLATE_ID` 和 `A8_RIGHT_ID`
- [x] 1.4 从 `load_a8_config` 和 `save_a8_config` 函数中移除 template_id/right_id 相关逻辑

## 2. 后端提交逻辑调整

- [x] 2.1 修改 `A8Client.__init__`，移除 `right_id` 参数（不再需要在构造时传入）
- [x] 2.2 修改 `send_report_cap4` 方法，接收 `template_id` 作为参数
- [x] 2.3 在 `send_report_cap4` 或 `_get_create_detail_by_template_id` 响应处理中，从 views[0].rightId 提取 right_id
- [x] 2.4 修改 `a8.py` 中的 `/submit` 接口，从请求体获取 `template_id` 并传递到 `send_report_cap4`

## 3. 前端 Settings 调整

- [x] 3.1 从 `Settings.vue` 移除 `template_id` 表单项
- [x] 3.2 从 `Settings.vue` 移除 `right_id` 表单项
- [x] 3.3 从 `a8Form` 响应式对象中移除 `template_id` 和 `right_id` 字段
- [x] 3.4 更新 `loadA8Config` 方法，忽略返回数据中的 template_id 和 right_id 字段

## 4. 前端提交表单调整

- [x] 4.1 在提交工时表单组件中增加模板选择下拉框
- [x] 4.2 表单打开时调用 `/a8/templates` API 获取模板列表
- [x] 4.3 模板加载失败时显示错误提示和重试按钮
- [x] 4.4 模板列表为空时显示友好提示
- [x] 4.5 在提交请求数据中包含选中的 `template_id`

## 5. API 类型调整

- [x] 5.1 更新 `A8Config` 接口类型，移除 `template_id` 和 `right_id`
- [x] 5.2 更新 `A8SubmitRequest` 或等效的提交参数，增加 `template_id` 字段

## 6. 验证测试

- [ ] 6.1 验证 Settings 页面不再显示 template_id 和 right_id 配置项
- [ ] 6.2 验证提交工时表单可以正确加载并选择模板
- [ ] 6.3 验证提交工时成功，right_id 从接口动态获取
