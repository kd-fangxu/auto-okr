## 1. 后端 A8 服务层

### 1.1 创建 `backend/app/services/a8_service.py`

- [x] 1.1.1 实现 `A8Client` 类
  - [x] `__init__(a8_url, auto_ignore_push_warning)` 初始化
  - [x] `login()` / `login_with_cache()` — 登录获取 Cookie
  - [x] `get_user_template_list()` — 获取用户模板列表
  - [x] `send_report()` — 发送或暂存工时报告（主流程）

- [x] 1.1.2 实现登录工具类 `A8LoginUtils`
  - [x] `login()` — 单次登录
  - [x] `login_with_cache()` — 带缓存的登录（避免频繁请求）

- [x] 1.1.3 实现待办工具类 `A8TodoUtils`
  - [x] `get_user_work_hour_todo_list()` — 获取工时待办列表
  - [x] `batch_approval()` — 批量审批

- [x] 1.1.4 实现表单构建 `build_save_entity()`
  - [x] `get_collaboration_info()` — 获取协同信息
  - [x] `get_create_detail_by_template_id()` — 获取模板创建详情
  - [x] `merge_report_detail()` — 按日期+类型聚合工时
  - [x] `transfer_report_detail_do_list_to_formson()` — 转换工时数据

- [x] 1.1.5 实现表单提交
  - [x] `save_or_update()` — 保存表单数据
  - [x] `submit_form_data()` — 提交表单（发送/存草稿）
  - [x] `check_affair_and_lock()` — 事务锁检查

- [x] 1.1.6 实现行操作
  - [x] `add_formson_row()` — 新增行
  - [x] `delete_formson_row()` — 删除行
  - [x] `bind_job_relation_data()` — 绑定任务关系

### 1.2 创建 `backend/app/api/a8.py`

- [x] 1.2.1 实现 A8 配置 API
  - [x] `GET /api/a8/config` — 获取配置（密码脱敏）
  - [x] `POST /api/a8/config` — 保存配置
  - [x] `POST /api/a8/test` — 测试连接

- [x] 1.2.2 实现模板和提交 API
  - [x] `GET /api/a8/templates` — 获取模板列表
  - [x] `POST /api/a8/preview` — 预览聚合后的工时汇总
  - [x] `POST /api/a8/submit` — 提交工时报告
  - [x] `POST /api/a8/save-draft` — 保存草稿

- [x] 1.2.3 实现待办 API
  - [x] `POST /api/a8/batch-approve` — 批量审批待办

### 1.3 创建 `backend/app/services/a8_auto_fill_agent.py`

**智能体：自动补全缺失工作日（基于 LangChain）**

- [ ] 1.3.1 Agent 设计
  - [ ] 复用项目已有的 LangChain Agent 框架（`backend/app/services/agent/factory.py`）
  - [ ] 输入：报告内容、缺失日期列表、已填写的工时条目
  - [ ] 输出：为每个缺失工作日生成工时条目（日期、任务类型、工时、描述）
  - [ ] 工具：只读工具（读文件、搜索），不执行写操作

- [ ] 1.3.2 缺失日期检测
  - [ ] 根据报告日期范围 + 工作日规则（周一~周五）计算缺失的日期
  - [ ] 对比已有工时条目，排除已有数据的日期

- [ ] 1.3.3 Agent Prompt 设计
  - [ ] System prompt：你是工时助手，根据周报/月报内容，为缺失的工作日生成合理的工时条目
  - [ ] User prompt：包含报告全文 + 缺失日期列表 + 已填写条目示例
  - [ ] 要求输出结构化 JSON：每条包含 date, job_type, cost_hours, description

### 1.4 在 `backend/app/api/__init__.py` 中注册 a8 路由

- [x] 已在 `__init__.py` 中注册 a8_router

### 1.5 更新 `backend/requirements.txt`

- [x] `beautifulsoup4` 和 `pyyaml` 已存在于 requirements.txt

## 2. 前端 API 封装

- [x] 2.1 创建 `frontend/src/api/a8.ts`
  - [x] 封装所有 A8 API 调用

## 3. 前端 A8 配置区域

- [x] 3.1 修改 `frontend/src/views/Settings.vue`
  - [x] 添加 A8 配置区域（URL、用户名、密码）
  - [x] 连接测试按钮
  - [x] 保存按钮

## 4. 前端 A8 工时提交 UI

### 4.1 创建 `frontend/src/views/okr/A8SubmitDialog.vue`

**交互流程：**

1. **入口**：用户在报告列表页勾选 N 份报告，点击底部「提交到 A8」按钮
2. **打开对话框**：弹出 A8SubmitDialog，默认显示「预览模式」
3. **预览模式**：
   - 顶部显示「已选 N 份报告」，列出每份报告的标题、日期范围、总工时
   - **缺失日期提示**：若检测到报告跨度内有缺失工作日，显示警告条：「检测到 X 个缺失工作日，点击 AI 自动补全」
   - 聚合汇总区：按「日期 + 任务类型」合并后的条目列表
   - 底部操作区：[修改聚合] [AI 补全缺失工作日] [保存草稿] [确认提交]
4. **AI 补全流程**（点击「AI 补全缺失工作日」）：
   - 显示 Loading：「AI 正在分析报告内容并生成工时条目...」
   - 调用 `POST /api/a8/auto-fill`，传入已选报告内容 + 缺失日期
   - AI 智能体阅读报告，推断每个缺失日的工作内容
   - 返回补全后的工时条目列表，用户可编辑确认
   - 点击「确认添加」将条目合并到聚合列表
5. **修改聚合模式**：
   - 用户可以手动调整每个聚合条目的工时数值
   - 可以删除不需要的条目
   - 可以新增条目
   - 点击「完成聚合」返回预览模式
6. **确认提交**：
   - 调用 `POST /api/a8/submit`
   - 显示 Loading，提交成功后显示「提交成功」提示
   - 关闭对话框，刷新报告列表

### 4.2 修改 `frontend/src/views/okr/Reports.vue`

- [x] 报告列表新增复选框列（第一列）
- [x] 列表顶部显示已选报告数量和总工时
- [x] 选中报告后，底部吸底显示「提交到 A8」按钮
- [x] 已提交的报告显示绿色「已提交」标签
- [x] 支持「全选当前页」

### 4.3 在 `frontend/src/api/index.ts` 导出 a8 API

- [x] 4.3 `frontend/src/api/a8.ts` 已创建（独立模块，无需在 index.ts 导出）

## 5. 数据模型扩展

- [ ] 5.1 检查 `report_detail` 表是否已有 `jira_job_code` 字段
- [ ] 5.2 如需要，在 `backend/app/models/database.py` 添加字段映射

## 6. 测试

- [ ] 6.1 本地 A8 连接测试
- [ ] 6.2 模板获取测试
- [ ] 6.3 草稿保存测试
- [ ] 6.4 工时提交测试
- [ ] 6.5 批量审批测试
- [ ] 6.6 AI 自动补全缺失工作日测试
