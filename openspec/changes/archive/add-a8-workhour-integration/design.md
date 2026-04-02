## Context

### 当前状态
- 项目已有 auto-okr 功能，包含 OKR 报告生成和展示
- 已有 `ReportDetailDO` 和 `ReportDO` 数据模型
- 后端使用 FastAPI，前端使用 Vue 3 + Element Plus
- A8 系统运行于 `http://120.35.0.67:28101`，使用 Cookie 认证

### 需求背景
- 用户希望将周报/月报一键提交到 A8 工时系统
- 支持多份报告合并提交（按日期+任务类型聚合）
- 需要在 A8 中填写"工时标题"和"工时条目"

### 约束
- A8 使用逆向接口（非官方 API），需要解析 HTML 和 FormData
- 需要处理 A8 的事务锁、校验规则等复杂流程
- 单用户模式，不需要多用户认证
- A8 登录 Cookie 需要缓存复用

## Goals / Non-Goals

**Goals:**
- 将 `A8Client.java` 完整翻译为 Python 服务
- 后端提供 REST API 封装 A8 所有操作
- 前端在报告列表页支持多选并提交到 A8
- 支持提交前预览确认
- 支持保存草稿

**Non-Goals:**
- A8 模板的自定义配置（使用已有模板）
- 多用户 A8 账号管理
- A8 审批流程的详细跟踪

## Data Model

### A8 配置（存储在 settings 表）

```python
# key: 'a8_config'
# value: JSON
{
    "url": "http://120.35.0.67:28101",
    "username": "xxx",
    "password": "xxx",
    "template_id": "6207023474915167786",  # 系统预设模板
    "auto_approve": True  # 是否自动审批
}
```

### 报告详情关联 Jira

```python
# ReportDetailDO 已有字段，或需新增
class ReportDetailDO:
    jira_job_code: str  # Jira Issue Key，如 "PROJ-123"
```

### A8 工时聚合

提交到 A8 时，按以下维度聚合工时条目：
- `activity_date`: 工时日期
- `job_type`: 任务类型（开发/Bug/需求等）
- `jira_job_code`: Jira Issue Code（用于 A8 关联任务）

A8 API 要求：
- 按日期 + 任务类型聚合多条工时
- 工时描述包含 Jira Issue Code + 工作内容

## API Design

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/a8/config | 获取 A8 配置（密码脱敏） |
| POST | /api/a8/config | 保存 A8 配置 |
| POST | /api/a8/test | 测试 A8 连接 |
| GET | /api/a8/templates | 获取用户模板列表 |
| POST | /api/a8/submit | 提交工时报告 |
| POST | /api/a8/save-draft | 保存工时草稿 |
| POST | /api/a8/batch-approve | 批量审批待办 |

### /api/a8/submit 请求体

```json
{
    "report_ids": [1, 2, 3],           // 要提交的 report_id 列表
    "summary": "本周工作总结",          // 工时标题
    "category_map": {                   // 工作分类到 A8 任务类型的映射
        "开发": "开发",
        "Bug修复": "Bug"
    },
    "confirmed": false                  // 是否已确认（校验警告时需要）
}
```

### /api/a8/submit 响应

```json
{
    "success": true,
    "message": "提交成功",
    "data": {
        "submit_id": "xxx",
        "total_hours": 32.5,
        "items_count": 5
    }
}
```

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                        Frontend                            │
│  ┌────────────────┐  ┌────────────────────────────────┐  │
│  │ Settings       │  │ Reports.vue                     │  │
│  │ (A8配置区域)   │  │ - 报告列表多选                  │  │
│  │                │  │ - [提交到A8] 按钮              │  │
│  │                │  │ - A8SubmitDialog.vue (预览确认) │  │
│  └────────────────┘  └────────────────────────────────┘  │
└─────────────────────────┬────────────────────────────────┘
                          │ HTTP
┌─────────────────────────▼────────────────────────────────┐
│                     Backend (FastAPI)                       │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  /api/a8/*                                           │ │
│  └─────────────────────┬────────────────────────────────┘ │
│                        │                                   │
│  ┌─────────────────────▼────────────────────────────────┐  │
│  │  a8_service.py                                      │  │
│  │  - login() / login_with_cache()                    │  │
│  │  - get_template_list()                             │  │
│  │  - get_collaboration_info()                        │  │
│  │  - build_save_entity()                              │  │
│  │  - save_or_update()                                │  │
│  │  - submit_form()                                    │  │
│  │  - batch_approve()                                  │  │
│  └─────────────────────┬────────────────────────────────┘  │
│                        │                                   │
│  ┌─────────────────────▼────────────────────────────────┐  │
│  │  A8LoginUtils.java 等效 Python 实现                   │  │
│  │  - RestTemplate → requests                          │  │
│  │  - Jsoup → BeautifulSoup                           │  │
│  │  - Cookie 管理与缓存                                │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  SQLite (settings 表)                                │  │
│  │  key=a8_config                                       │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

## A8 接口逆向要点（Java → Python 映射）

| Java 实现 | Python 实现 | 说明 |
|-----------|-------------|------|
| `RestTemplate` | `requests.Session` | HTTP 客户端 |
| `Jsoup.parse(html)` | `BeautifulSoup(html, 'html.parser')` | HTML 解析 |
| `element.selectFirst()` | `soup.select_one()` | CSS 选择器 |
| `URLEncodeUtil.encode()` | `urllib.parse.quote()` | URL 编码 |
| Cookie 缓存 | `requests.Session` + 文件缓存 | 登录态保持 |
| `StopWatch` | `time.time()` | 性能计时 |

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| A8 接口变更导致逆向失效 | 预留连接测试功能，错误信息友好 |
| A8 登录 Cookie 过期 | 实现自动重新登录 |
| 工时聚合逻辑复杂 | 参考 Java 实现，按日期+类型聚合 |
| A8 校验规则警告（如请假关键词） | 支持 `confirmed` 参数处理 |
