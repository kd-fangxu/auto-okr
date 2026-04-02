## Why

当前团队使用 A8 系统管理工时，需要在 auto-okr 的 auto-okr 周月报功能中，将已生成的 OKR 报告直接提交到 A8 系统。用户可在前端勾选多份周报/月报，生成 A8 工时提交单，确认后一键推送。

现有 `A8Client.java`（基于逆向工程封装）实现了：
- 工时模板获取
- 工时推送（提交/草稿）
- 代办审批

需要将其翻译为 Python 服务，并集成到 auto-okr 功能中。

## What Changes

1. **后端：新增 A8 Python 服务**
   - 新增 `backend/app/services/a8_service.py`
   - 实现 A8 登录（Cookie 管理，含缓存）
   - 实现工时模板获取
   - 实现工时表单构造与推送（提交/草稿）
   - 实现待办审批

2. **后端：新增 A8 API**
   - 新增 `backend/app/api/a8.py`
   - `GET /api/a8/config` — 获取 A8 配置
   - `POST /api/a8/config` — 保存 A8 配置
   - `POST /api/a8/test` — 测试 A8 连接
   - `GET /api/a8/templates` — 获取用户模板列表
   - `POST /api/a8/submit` — 提交工时报告
   - `POST /api/a8/save-draft` — 保存工时草稿
   - `POST /api/a8/batch-approve` — 批量审批待办

3. **前端：新增 A8 工时提交 UI**
   - 在报告列表页新增「提交到 A8」按钮
   - 多选周报/月报，生成 A8 提交预览
   - 确认后执行推送

4. **前端：A8 配置区域**
   - 在 Settings 页面增加 A8 配置区域
   - A8 URL、用户名、密码配置
   - 连接测试按钮

5. **数据模型扩展**
   - settings 表新增 `a8_config` 配置项
   - report_detail 表关联 Jira Issue Code（A8 推送时需要）

## Capabilities

### New Capabilities

- `a8-backend`: 后端 A8 服务层和 API，封装 A8 逆向接口调用
- `a8-frontend`: 前端 A8 工时提交页面，勾选报告生成 A8 提交单

### Modified Capabilities

- `auto-okr-reports`: 扩展报告列表，支持多选并提交到 A8
- `settings`: 新增 A8 配置区域
