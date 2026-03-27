# 历史报告功能优化方案

## 需求分析
1. **时间精度**：将历史报告列表和顶部详情中的时间显示格式，从当前的精确到日（`YYYY-MM-DD`）修改为精确到分（`YYYY-MM-DD HH:mm`）。
2. **查询功能**：在左侧“历史报告”面板的工具栏中增加查询条件，支持：
   - **日期过滤**：选择时间范围。
   - **类型过滤**：支持按类型（日报、周报、月报）筛选。
   - **关键字查询**：支持搜索项目名称或报告内容。
3. **后端接口调整**：调整 `GET /reports` 接口，支持接收新的查询参数（日期范围、类型、关键字），并在数据库查询时加入对应的 `WHERE` 条件。

## 实施步骤

### 1. 后端接口修改 (`backend/app/api/reports.py`)
- **调整路由参数**：在 `get_reports` 接口中，增加以下参数：
  - `start_date: Optional[str] = None`
  - `end_date: Optional[str] = None`
  - `keyword: Optional[str] = None`
  - *注：`type` 参数已存在，继续保留。*
- **更新 SQL 查询**：
  - 如果提供了 `start_date`，增加条件 `r.created_at >= ?`。
  - 如果提供了 `end_date`，增加条件 `r.created_at <= ?` (注意补全时间范围或直接按字符串比较)。
  - 如果提供了 `keyword`，增加条件 `(r.detail LIKE ? OR r.content LIKE ?)`。
- **返回数据**：接口依然返回带有 `project_name` 等信息的报告列表。

### 2. 前端时间显示调整 (`frontend/src/views/Reports.vue`)
- **修改 `formatDate` 函数**：将原来只截取前 10 位的逻辑（`dateStr.split(' ')[0]`），改为截取到分钟：
  ```javascript
  const formatDate = (dateStr: string) => {
    if (!dateStr) return "";
    // 后端 sqlite datetime 一般格式如 "2023-10-10 12:30:45"
    // 取前 16 位即 "2023-10-10 12:30"
    return dateStr.substring(0, 16);
  };
  ```

### 3. 前端查询功能开发 (`frontend/src/views/Reports.vue`)
- **添加查询状态**：定义一个响应式的 `searchParams` 对象：
  ```javascript
  const searchParams = ref({
    keyword: "",
    type: "",
    dateRange: [] as [string, string] | []
  });
  ```
- **UI 布局修改**：
  - 在 `.panel-toolbar` 中，将原有的单行“新建报告”按钮重构为两部分：
    1. **搜索区域**：包含关键字输入框、类型选择下拉框、日期范围选择器，以及一个“搜索”按钮。
    2. **操作区域**：“新建报告”按钮。
  - 考虑到侧边栏宽度有限（280px-500px），需要设计成紧凑型表单或在输入框旁加个过滤图标展开高级搜索，推荐使用：
    - 顶部一个 `el-input` 用于关键字搜索。
    - 下方放置类型选择和时间范围选择。
    - （或考虑点击“筛选”按钮展开更多条件）。
- **请求逻辑修改 (`fetchData`)**：
  - 修改 `api.get("/reports")` 调用，将 `searchParams` 作为 `params` 传递给后端。
  - 触发查询时，重置数据并调用 `fetchData`。

### 4. 确认验证
- 验证时间是否显示为 `YYYY-MM-DD HH:mm`。
- 验证各个过滤条件（关键字、日期、类型）是否能正确联动并刷新报告列表。
- 验证无匹配数据时的 Empty 状态显示。