## 1. 后端 Jira 服务层

- [x] 1.1 创建 `backend/app/services/jira_service.py`
  - 复用 `mcp/jira-mcp-python/src/jira_client.py` 的 JiraClient
  - 实现 `load_config()` / `save_config()` 从 settings 表读写 Jira 配置
  - 实现 `get_client()` lazy init，支持自动重新登录
  - 封装 `get_issues(jql, max_results)` / `get_projects()` / `list_queries()`
- [x] 1.2 创建 `backend/app/api/jira.py`
  - `GET /api/jira/config` — 获取配置（密码脱敏）
  - `POST /api/jira/config` — 保存配置
  - `POST /api/jira/test` — 测试连接
  - `GET /api/jira/issues` — 获取 issues（支持 jql / query_name 参数）
  - `GET /api/jira/projects` — 获取项目列表
  - `GET /api/jira/queries` — 获取预设查询列表
- [x] 1.3 在 `backend/app/api/__init__.py` 中注册 jira 路由
- [x] 1.4 更新 `backend/requirements.txt` 添加 beautifulsoup4、pyyaml、requests

## 2. 前端 API 封装

- [x] 2.1 创建 `frontend/src/api/jira.ts` — 封装所有 Jira API 调用

## 3. 前端 Jira 看板页面

- [x] 3.1 创建 `frontend/src/views/okr/JiraBoard.vue`
  - 预设查询快捷切换（按钮组）
  - 任务列表表格（key、类型、摘要、状态、优先级、经办人、更新时间）
  - 自定义 JQL 输入框
  - 加载状态和空状态处理
  - 未配置提示
- [x] 3.2 在 `frontend/src/router/index.ts` 添加 `/okr/jira` 路由

## 4. 前端 Jira 配置

- [x] 4.1 修改 `frontend/src/views/Settings.vue` 添加 Jira 配置区域
  - URL、用户名、密码表单
  - 连接测试按钮
  - 保存按钮
  - 配置状态标签

## 5. 菜单入口

- [x] 5.1 在侧边栏 auto-okr 子菜单添加「Jira 看板」导航入口
