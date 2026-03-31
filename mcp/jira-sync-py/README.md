# Jira-Notion 数据同步与统计工具

本项目提供两个核心工具：`jira_to_notion` 用于将JIRA数据同步到Notion，`notion_stats` 用于从Notion获取数据并生成统计报告。

## 环境搭建

### 1. 安装Python环境

需要 Python 3.8+ 版本。推荐使用 conda 或 venv 创建独立环境：

```bash
# 使用 conda（推荐）
conda create -n jira_notion python=3.11
conda activate jira_notion

# 或使用 venv
python -m venv jira_notion
source jira_notion/bin/activate  # Linux/Mac
# 或 jira_notion\Scripts\activate  # Windows
```

### 2. 安装依赖

```bash
pip install requests beautifulsoup4 python-dotenv
```

### 3. 安装 opencode CLI（用于AI分析功能）

`notion_stats.py` 的 `--analyze` 功能需要调用 opencode 进行AI分析。

```bash
# macOS / Linux
brew install anomalyco/tap/opencode

# 或使用 curl 安装
curl -sSL https://raw.githubusercontent.com/anomalyco/opencode/main/install.sh | sh
```

Windows 用户参考：[opencode 安装文档](https://opencode.ai)

### 4. 配置环境变量

复制项目中的 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入实际配置：

```env
# JIRA配置
JIRA_URL=http://your-jira-server:port
JIRA_USERNAME=your_username
JIRA_PASSWORD=your_password

# Notion配置
NOTION_API_KEY=your_notion_integration_token
PARENT_PAGE_ID=your_parent_page_id
```

### 5. 配置Notion Integration

1. 访问 [Notion Developers](https://www.notion.so/my-integrions) 创建 Integration
2. 在目标Notion页面中点击 `...` → `Connect to` 添加 Integration
3. 获取 `Internal Integration Token` 填入 `NOTION_API_KEY`
4. 从页面URL获取父页面ID（格式：`https://notion.so/page-name-xxxxxxxxxxxxxxxxxxxxxx`，ID为最后32位字符）

### 6. 验证安装

运行以下命令验证环境和依赖是否正确配置：

```bash
# 验证Python版本
python --version

# 验证依赖已安装
python -c "import requests; import bs4; import dotenv; print('依赖检查通过')"

# 验证opencode已安装（用于AI分析功能）
opencode --version

# 测试JIRA同步（需要先在.env中配置JIRA和Notion）
python jira_to_notion.py

# 测试Notion同步
python notion_stats.py --sync

# 测试AI分析功能
python notion_stats.py --stats --analyze
```

**常见问题：**
- 如果遇到 `ModuleNotFoundError`，请确认已激活虚拟环境
- 如果JIRA登录失败，检查 `JIRA_URL`、`JIRA_USERNAME`、`JIRA_PASSWORD` 是否正确
- 如果Notion同步失败，检查 `NOTION_API_KEY` 是否有效，以及Integration是否已连接父页面

---

## 环境配置

在项目根目录创建 `.env` 文件：

```env
# JIRA配置
JIRA_URL=http://your-jira-server:port
JIRA_USERNAME=your_username
JIRA_PASSWORD=your_password

# Notion配置
NOTION_API_KEY=your_notion_integration_token
PARENT_PAGE_ID=your_parent_page_id

# Notion 同步配置
NOTION_SYNC_PARENT_PAGE_ID=your_parent_page_id
NOTION_SYNC_DATABASES=数据库名称1,数据库名称2
NOTION_SYNC_FORCE_SYNC=true

# JQL查询语句
JQL_QUERY=your_jql_query
```

**获取Notion配置：**
1. 访问 [Notion Developers](https://www.notion.so/my-integrations) 创建Integration
2. 在Notion页面中点击 `...` → `Connect to` 添加Integration
3. 获取 `Internal Integration Token` 作为 `NOTION_API_KEY`
4. 获取父页面ID（URL中以 `-` 分隔的32位字符）

---

## jira_to_notion.py

将JIRA问题按版本分组同步到Notion数据库。

### 功能

- 登录JIRA并通过JQL查询获取问题
- 按 `affectedVersion` 自动分组
- 在Notion中为每个版本创建数据库
- 将JIRA问题字段映射到Notion属性

### 运行

```bash
python jira_to_notion.py
```

### 字段映射

| JIRA字段 | Notion字段 |
|----------|------------|
| key | 问题Key |
| summary | 摘要 |
| issuetype | 类型 |
| status | 状态 |
| assignee | 负责人 |
| customfield_10204 | 开发人员 |
| created | 任务创建日期 |
| components | 产品模块 |
| priority | 优先级 |
| reporter | 报告人 |
| fixVersions | 修复版本 |
| timeoriginalestimate | 原始估计时间 |
| timespent | 已用时间 |
| remainingestimate | 剩余时间 |

---

## notion_stats.py

从Notion同步数据并生成统计报告。

### 功能

- 同步Notion数据库到本地JSON文件
- 统计本周新增、完成率、待处理问题
- 按类型+开发人员维度分析
- 按产品模块统计
- 生成AI分析报告

### 命令行参数

```bash
# 同步数据到本地
python notion_stats.py --sync

# 统计本地数据并生成报告
python notion_stats.py --stats

# 统计并自动生成AI分析报告（推荐）
python notion_stats.py --stats --analyze

# 输出报告到文件
python notion_stats.py --stats --analyze --output report.md

# 使用已有分析报告
python notion_stats.py --stats --report analysis_result.json

# 强制重新同步（忽略本地缓存）
python notion_stats.py --sync --force

# 只统计指定数据库
python notion_stats.py --stats --database "医疗智慧协同平台V2.0.3.0"
```

### 统计指标

1. **完成情况** - 按类型和开发人员统计待处理/已完成数量
2. **本周新增** - 统计过去7天新增的任务
3. **产品模块** - 按组件维度统计
4. **遗留问题** - 列出所有待处理任务

### 输出文件

- `notion_data/*.json` - 各数据库本地缓存
- `stats_for_analysis.json` - 统计数据（用于AI分析）
- `analysis_result.json` - AI分析结果
- `report.md` - 生成的报告文件

---

## 工作流程示例

### 完整同步流程

```bash
# 1. 同步JIRA数据到Notion
python jira_to_notion.py

# 2. 同步Notion数据到本地
python notion_stats.py --sync

# 3. 生成统计报告（含AI分析）
python notion_stats.py --stats --analyze --output report.md
```

### 定时任务

可配合cron定时执行：

```bash
# 每天早上9点执行
0 9 * * * cd /path/to/project && python notion_stats.py --sync --force && python notion_stats.py --stats --analyze --output report.md
```