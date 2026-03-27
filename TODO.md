# Auto-OKR v2.0 待办清单

## 一、模板 Skill 化

### 目标
将报告模板抽象为可复用的 "Skill"，支持更灵活的报告生成逻辑。

### 功能点
- [ ] 设计 Skill 数据结构（名称、描述、参数、执行逻辑）
- [ ] 支持内置 Skill（日报、周报、月报）
- [ ] 支持自定义 Skill 创建和编辑
- [ ] Skill 支持参数化（时间范围、项目筛选、人员筛选等）
- [ ] Skill 支持多步骤执行（获取数据 → 处理数据 → 生成报告）
- [ ] Skill 市场/分享机制（可选）

### 数据结构设计
```typescript
interface Skill {
  id: string
  name: string           // 如：周报生成、代码审查总结
  description: string
  category: string       // 如：report, analysis, summary
  parameters: Parameter[] // 输入参数定义
  steps: Step[]          // 执行步骤
  template: string       // 提示词模板
  output_format: string  // 输出格式
}

interface Parameter {
  name: string
  type: 'string' | 'number' | 'date' | 'project' | 'author'
  required: boolean
  default?: any
  description: string
}

interface Step {
  type: 'git_query' | 'api_call' | 'data_process' | 'ai_generate'
  config: object
}
```

---

## 二、数据源插件化

### 目标
支持多种数据源，不仅限于 Git，还可以接入 Jira、禅道、飞书等。

### 功能点
- [ ] 设计数据源插件接口
- [ ] 实现 Git 数据源插件（已有，重构）
- [ ] 实现 Jira 数据源插件
- [ ] 实现禅道数据源插件
- [ ] 实现飞书/钉钉数据源插件
- [ ] 支持自定义数据源插件开发
- [ ] 数据源配置管理界面

### 插件接口设计
```typescript
interface DataSourcePlugin {
  id: string
  name: string
  type: string           // git, jira, zentao, feishu
  icon: string
  configSchema: object   // 配置表单 schema
  
  // 核心方法
  connect(config: any): Promise<boolean>
  fetchData(params: FetchParams): Promise<DataItem[]>
  testConnection(config: any): Promise<boolean>
}

interface FetchParams {
  startDate: Date
  endDate: Date
  projects?: string[]
  authors?: string[]
  filters?: object
}

interface DataItem {
  id: string
  title: string
  description?: string
  date: Date
  author?: string
  project?: string
  type: string           // commit, task, issue, mr
  url?: string
  metadata?: object
}
```

### 支持的数据源
| 数据源 | 类型 | 说明 |
|--------|------|------|
| Git | git | 本地 Git 仓库（已有） |
| GitHub | github | GitHub API |
| GitLab | gitlab | GitLab API |
| Jira | jira | Jira REST API |
| 禅道 | zentao | 禅道 API |
| 飞书 | feishu | 飞书文档/任务 |
| 钉钉 | dingtalk | 钉钉待办 |
| Notion | notion | Notion API |

---

## 三、报告操作插件化

### 目标
报告生成后支持多种操作，如发送到邮箱、保存到云盘、发布到 Wiki 等。

### 功能点
- [ ] 设计操作插件接口
- [ ] 实现本地保存操作（已有）
- [ ] 实现邮件发送操作
- [ ] 实现飞书/钉钉消息发送
- [ ] 实现 Confluence 发布
- [ ] 实现 Notion 发布
- [ ] 支持自定义 Webhook
- [ ] 操作配置管理界面

### 插件接口设计
```typescript
interface ActionPlugin {
  id: string
  name: string
  type: string           // email, feishu, webhook, confluence
  icon: string
  configSchema: object
  
  // 核心方法
  execute(report: Report, config: any): Promise<ActionResult>
  test(config: any): Promise<boolean>
}

interface Report {
  id: number
  title: string
  content: string        // Markdown
  type: string
  projects: string[]
  generatedAt: Date
  detail: object
}

interface ActionResult {
  success: boolean
  message: string
  url?: string           // 发布后的链接
  data?: object
}
```

### 支持的操作
| 操作 | 类型 | 说明 |
|------|------|------|
| 本地保存 | local | 保存到本地文件（已有） |
| 复制到剪贴板 | clipboard | 复制内容（已有） |
| 发送邮件 | email | SMTP 发送邮件 |
| 飞书消息 | feishu | 发送到飞书群/个人 |
| 钉钉消息 | dingtalk | 发送到钉钉群 |
| 企业微信 | wecom | 发送到企业微信群 |
| Confluence | confluence | 发布到 Confluence 页面 |
| Notion | notion | 创建 Notion 页面 |
| Webhook | webhook | 发送到自定义 URL |

---

## 四、架构调整

### 插件系统
- [ ] 设计插件加载机制
- [ ] 插件目录结构规范
- [ ] 插件配置存储
- [ ] 插件热加载（可选）

### 目录结构
```
auto-okr/
├── plugins/
│   ├── data-sources/
│   │   ├── git/
│   │   ├── jira/
│   │   └── feishu/
│   ├── actions/
│   │   ├── email/
│   │   ├── feishu/
│   │   └── webhook/
│   └── skills/
│       ├── daily-report/
│       ├── weekly-report/
│       └── custom/
├── backend/
├── frontend/
└── electron/
```

---

## 五、优先级

### P0 - 必须
- [ ] 模板 Skill 化基础架构
- [ ] 数据源插件接口设计
- [ ] 操作插件接口设计

### P1 - 重要
- [ ] Git 数据源插件重构
- [ ] 邮件发送操作
- [ ] 飞书消息操作

### P2 - 可选
- [ ] Jira/禅道数据源
- [ ] Confluence 发布
- [ ] 插件市场

---

## 六、时间规划

- **v2.0-alpha**: 插件架构 + Git 数据源重构
- **v2.0-beta**: 邮件 + 飞书操作
- **v2.0-rc**: 更多数据源和操作
- **v2.0**: 稳定版发布

---

*创建时间: 2026-03-20*
*版本: v2.0 规划*
