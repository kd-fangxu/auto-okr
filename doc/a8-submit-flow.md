# A8 工时提交流程

## 时序图

```mermaid
sequenceDiagram
    participant Frontend
    participant PythonBackend as Python Backend
    participant A8Server as A8 Server

    Frontend->>PythonBackend: 1. 调用 /api/a8/submit<br/>(template_id, report_ids)
    PythonBackend->>A8Server: 2. 登录获取 Cookie<br/>(username, password)
    A8Server-->>PythonBackend: 返回 JSESSIONID Cookie

    PythonBackend->>A8Server: 3. 获取 CollaborationInfo<br/>/seeyon/collaboration/collaboration.do<br/>?method=newColl&from=templateNewColl&templateId={template_id}
    A8Server-->>PythonBackend: 返回 HTML

    Note over PythonBackend: 解析 HTML 获取：<br/>- summary_id<br/>- form_record_id<br/>- form_app_id<br/>- body_type<br/>- colMainData<br/>- workflow_definition<br/>- comment_deal

    PythonBackend->>A8Server: 4. 调用 /seeyon/rest/cap4/form/createOrEdit<br/>(POST, rightId=A8_RIGHT_ID硬编码, moduleId=template_id)
    A8Server-->>PythonBackend: 返回表单数据

    Note over PythonBackend: 解析响应获取：<br/>- content.id<br/>- content.contentDataId<br/>- views[0].rightId

    PythonBackend->>PythonBackend: 5. 构建 saveEntity

    PythonBackend->>A8Server: 6. checkAffairAndLock4NewColJson<br/>/seeyon/ajax.do?method=ajaxAction&managerName=colManager
    Note over PythonBackend: body: managerMethod=checkAffairAndLock4NewColJson&arguments=["{summary_id}","false"]

    PythonBackend->>A8Server: 7. 保存表单<br/>/seeyon/rest/cap4/form/saveOrUpdate<br/>(saveEntity with Referer header)
    A8Server-->>PythonBackend: 返回 SaveOrUpdateResult<br/>(包含 id, contentDataId)

    PythonBackend->>PythonBackend: 8. 构建提交参数<br/>colMainData, workflow_definition,<br/>comment_deal, attFileDomain, assDocDomain

    PythonBackend->>A8Server: 9. 提交协同表单<br/>/seeyon/collaboration/collaboration.do<br/>?method=send (正式提交)<br/>或 ?method=saveDraft (保存草稿)
    Note over PythonBackend: body: CSRFTOKEN=&_json_params={URLEncode(json)}
    A8Server-->>PythonBackend: 返回提交结果

    PythonBackend-->>Frontend: 返回提交结果
```

## 接口详情

### 1. 登录接口
- **URL**: `/seeyon/main.do?method=login`
- **Method**: POST
- **Content-Type**: `application/x-www-form-urlencoded`
- **参数来源**: 从 A8 配置获取
  - `login_username`: **A8 配置**中的 username
  - `login_password`: **A8 配置**中的 password（需加密）
- **返回**: `Set-Cookie: JSESSIONID=xxx; Path=/`

---

### 2. 获取 CollaborationInfo
- **URL**: `/seeyon/collaboration/collaboration.do?method=newColl&from=templateNewColl&templateId={template_id}`
- **Method**: GET
- **参数来源**:
  - `template_id`: **用户请求**中的 template_id（用户选择的模板）
  - `from`: **硬编码**为 `templateNewColl`
- **Cookie**: `JSESSIONID=xxx`（登录接口获取）
- **返回**: HTML 页面

**关键字段解析** (正则匹配，全部来自 HTML 解析):
| 字段 | 正则表达式 | 说明 | 来源 |
|------|-----------|------|------|
| summaryId | `var\s+summaryId\s*=\s*"([0-9-]+)"` | 协同实例ID | HTML 解析 |
| formRecordid | `var\s+formRecordid\s*=\s*"([0-9-]+)"` | 表单记录ID | HTML 解析 |
| formAppid | `var\s+formAppid\s*=\s*'([0-9-]+)'` | 表单应用ID | HTML 解析 |
| bodyType | `var\s+bodyType\s*=\s*'([^']+)'` | body类型 | HTML 解析 |
| matchRequestToken | `var\s+matchRequestToken\s*=\s*'([^']+)'` | 流程匹配令牌 | HTML 解析 |
| colMainData | HTML 中整个 `colMainData` 对象 | 协同主数据 | HTML 解析 |
| workflow_definition | HTML 中整个 `workflow_definition` 对象 | 流程定义 | HTML 解析 |
| comment_deal | HTML 中整个 `comment_deal` 对象 | 评论处理 | HTML 解析 |
| attFileDomain | HTML 中整个 `attFileDomain` 数组 | 附件域 | HTML 解析 |
| assDocDomain | HTML 中整个 `assDocDomain` 数组 | 关联文档域 | HTML 解析 |

---

### 3. 获取 Cap4 表单初始数据 (createOrEdit)
- **URL**: `/seeyon/rest/cap4/form/createOrEdit`
- **Method**: POST
- **Content-Type**: `application/json`
- **参数来源**:
  - `rightId`: **硬编码** `2347691809210188539.-1900397636481823472_2471550285259033538.8156955229971566454`
  - `moduleId`: **用户请求**中的 template_id
  - `_r`: **硬编码** `v`
  - `type`: **硬编码** `create`
  - `subState`: **硬编码**空字符串
  - `isSubFlow`: **硬编码** `false`
  - `moduleType`: **硬编码** `1`
  - `sourceType`: **硬编码**空字符串
  - `sourceId`: **硬编码**空字符串
  - `nocache`: **硬编码** `1`
  - `operateType`: **硬编码** `0`
  - `forceDb`: **硬编码** `true`
- **返回**:
  ```json
  {
    "code": "200",
    "data": {
      "content": {
        "id": "协同实例ID",
        "contentDataId": "表单数据ID"
      },
      "viewInfo": {
        "viewId": "视图ID"
      },
      "views": [{
        "rightId": "权限ID"
      }],
      "tableInfo": { ... }
    }
  }
  ```

---

### 4. 保存表单 (saveOrUpdate)
- **URL**: `/seeyon/rest/cap4/form/saveOrUpdate`
- **Method**: POST
- **Content-Type**: `application/json;charset=UTF-8`
- **Referer**: `http://pp.bosssoft.com.cn:28101/seeyon/common/cap4/template/display/pc/form/dist/index.html?_r=v&type=create&rightId={A8_RIGHT_ID}&moduleId={template_id}&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1`
- **Body** 参数来源:

**content 字段**:
| 字段 | 来源 | 说明 |
|------|------|------|
| moduleTemplateId | **用户请求** template_id | 用户选择的模板 |
| contentTemplateId | **createOrEdit 返回** content.contentTemplateId | |
| contentType | **硬编码** `20` | |
| moduleId | **collaborationInfo** summary_id | 协同实例ID |
| title | **构建** `工时报告-{日期}` | 当前日期 |
| rightId | **硬编码** A8_RIGHT_ID | |
| viewId | **createOrEdit 返回** viewInfo.viewId | |
| moduleType | **硬编码** `1` | |
| isMerge | **createOrEdit 返回** content.isMerge | |
| needCheckRule | **硬编码** `1` (正式) / `0` (草稿) | |
| needDataUnique | **硬编码** `1` | |
| needAutoCollect | **硬编码** `1` | |
| needSn | **createOrEdit 返回** content.needSn | |
| needCheckCustom | **硬编码** `1` | |
| allowQRScan | **硬编码** `false` | |
| barCode | **硬编码** `false` | |
| hasHtmlSignature | **硬编码** `0` | |
| supportIntelligentCheck | **硬编码** `true` | |
| requestId | **生成** UUID 不带横线 | |
| multiEdit | **硬编码** `false` | |
| saveType | **硬编码** `1` (正式) / `5` (草稿) | |
| optType | **硬编码** `""` (正式) / `saveAs` (草稿) | |
| checkNull | **硬编码** `1` (正式) / `0` (草稿) | |

**formmain_0471 字段** (主表数据):
| 字段 | 来源 | 说明 |
|------|------|------|
| field0029 | **构建** 统计日期 | |
| field0015 | **A8 配置** username | 填报人账号 |
| field0016 | **A8 配置** 或空 | 填报人姓名 |
| field0030 | **构建** 开始日期 | |
| field0031 | **计算** 总工时 | |
| field0032 | **用户请求** summary | 工时汇总说明 |
| 其他 | **空字符串** | |

**formson_0472 字段** (子表-任务进度):
| 字段 | 来源 | 说明 |
|------|------|------|
| field0010 | **生成** 序号 | |
| field0134 | **映射** category_map | 任务类型ID |
| field0012 | **构建** 任务名称 | |
| field0049 | **用户请求** report_detail.activity_date | 工时日期 |
| field0127 | **用户请求** report_detail.cost_hours | 已投入工时 |
| field0053 | **用户请求** report_detail.cost_hours | 投入工时 |
| field0064 | **用户请求** report_detail.description | 工时描述 |
| 其他 | **空字符串** | |

- **返回**:
  ```json
  {
    "code": 0,
    "data": {
      "success": 1,
      "code": "200",
      "message": "",
      "data": {
        "id": "保存记录的ID",
        "contentDataId": "表单数据ID"
      }
    }
  }
  ```

---

### 5. checkAffairAndLock4NewColJson
- **URL**: `/seeyon/ajax.do?method=ajaxAction&managerName=colManager&rnd={随机数}`
- **Method**: POST
- **Content-Type**: `application/x-www-form-urlencoded`
- **Cookie**: `JSESSIONID=xxx`（登录获取）
- **Body**:
  ```
  managerMethod=checkAffairAndLock4NewColJson&arguments=["{summary_id}","false"]
  ```
- **参数来源**:
  - `arguments[0]`: **collaborationInfo** summary_id
  - `arguments[1]`: **硬编码** `false`
- **返回**: `""` (空字符串表示成功)

---

### 6. 提交协同表单 (submitFormData)

#### 6.1 构建提交参数

**workflow_definition** (从 collaborationInfo.workflow_definition 克隆，来源: HTML 解析):
| 字段 | 来源 | 说明 |
|------|------|------|
| 所有字段 | **collaborationInfo.workflow_definition** | 直接克隆 |
| workflow_node_condition_input | **修改** | 保持原有的 matchRequestToken |

**colMainData** (从 collaborationInfo.colMainData 克隆并修改):
| 字段 | 来源 | 说明 |
|------|------|------|
| id | **collaborationInfo** summary_id | |
| tId | **硬编码** `6207023474915167786` | 系统模板ID |
| curTemId | **用户请求** template_id | |
| formRecordid | **createOrEdit 返回** content.contentDataId | |
| contentSaveId | **saveOrUpdate 返回** data.id | |
| contentDataId | **createOrEdit 返回** content.contentDataId | |
| contentTemplateId | **createOrEdit 返回** content.contentTemplateId | |
| contentRightId | **createOrEdit 返回** views[0].rightId | |
| contentZWID | **saveOrUpdate 返回** data.id | |
| bodyType | **collaborationInfo** body_type | |
| deadLineDateTime | **计算** 当前周周日 + 08:30 | |
| formtitle | **硬编码** `工时报告` | |
| process_info | **collaborationInfo.colMainData** | |
| processTermType | **硬编码** `0` | |
| importantLevel | **硬编码** `1` | |
| deadlineTemplate | **硬编码** `2880` | |
| 其他字段 | **克隆** collaborationInfo.colMainData | |

**comment_deal** (从 collaborationInfo.comment_deal 克隆):
| 字段 | 来源 | 说明 |
|------|------|------|
| id | **空字符串** | |
| pid | **硬编码** `0` | |
| clevel | **硬编码** `1` | |
| path | **硬编码** `00` | |
| moduleType | **硬编码** `1` | |
| moduleId | **collaborationInfo** summary_id | |
| ctype | **硬编码** `-1` | |

**attFileDomain**: **collaborationInfo.attFileDomain** 直接克隆

**assDocDomain**: **collaborationInfo.assDocDomain** 直接克隆

#### 6.2 发送提交请求
- **URL**: `/seeyon/collaboration/collaboration.do?method={send|saveDraft}`
- **Method**: POST
- **Content-Type**: `application/x-www-form-urlencoded`
- **Referer**: `http://pp.bosssoft.com.cn:28101/seeyon/collaboration/collaboration.do?method=newColl&templateId={template_id}&from=templateNewColl`
- **Body**:
  ```
  CSRFTOKEN=&_json_params={URLEncode(JSON.stringify(submitData))}
  ```
- **method 判断**:
  - 如果 `saveType="5"` 且 `optType="saveAs"`，则 `method=saveDraft`，设置 `saveAsFlag=saveAsDraft`
  - 否则 `method=send`
- **返回**: HTML 页面（错误时返回包含错误信息的 HTML）

---

## 关键常量

| 常量名 | 值 | 说明 |
|--------|-----|------|
| A8_RIGHT_ID | `2347691809210188539.-1900397636481823472_2471550285259033538.8156955229971566454` | Cap4 表单权限ID（硬编码） |
| from_type | `templateNewColl` | 协同模板类型 |
| TEMPLATE_ID_SYSTEM | `6207023474915167786` | 系统模板ID（工时报告原始） |

---

## 错误码

### Cap4 API 返回码 (saveOrUpdate)
| success | code | 说明 | 处理方式 |
|---------|------|------|----------|
| 1 | 200 | 成功 | 继续提交 |
| 0 | - | 保存失败 | 抛出异常 |
| 3 | 3003 | 数据校验错误 | 需要确认 |
| 3 | 3006 | 无权操作 | 重新登录 |
| 4 | 1003 | 操作异常 | 检查参数 |

### 协同提交返回
| 返回内容 | 说明 | 处理方式 |
|----------|------|----------|
| 空 HTML | 成功 | 流程完成 |
| 包含 error 文本 | 失败 | 抛出异常 |

---

## saveEntity 结构详解

### content 字段
| 字段 | 说明 |
|------|------|
| moduleTemplateId | 模板ID |
| contentTemplateId | 内容模板ID |
| contentType | 内容类型（默认20） |
| moduleId | 协同 summary_id |
| title | 工时报告标题 |
| rightId | 权限ID（硬编码） |
| viewId | 视图ID |
| moduleType | 模块类型（1） |
| isMerge | 是否合并（1） |
| needCheckRule | 是否检查规则（1=检查, 0=不检查） |
| saveType | 保存类型（1=正式保存, 5=草稿） |
| optType | 操作类型（saveAs=草稿） |

### formmain_0471 字段 (主表)
| 字段 | 说明 |
|------|------|
| field0029 | 统计日期 |
| field0015 | 填报人账号 |
| field0016 | 填报人姓名 |
| field0030 | 开始日期 |
| field0031 | 总工时 |
| field0032 | 工时说明 |

### formson_0472 字段 (子表-任务进度)
| 字段 | 说明 |
|------|------|
| field0010 | 序号 |
| field0134 | 任务类型ID |
| field0012 | 任务名称 |
| field0049 | 工时日期 |
| field0127 | 已投入工时 |
| field0053 | 投入工时 |
| field0064 | 工时描述 |

---

## Java 对比说明

### 调用顺序差异
| 步骤 | Java | Python (当前) |
|------|------|---------------|
| 1 | 登录 | 登录 |
| 2 | getCollaborationInfo | getCollaborationInfo |
| 3 | getCreateDetailByTemplateId (createOrEdit) | getCreateDetailByTemplateId (createOrEdit) |
| 4 | buildSaveEntity | buildSaveEntity |
| 5 | **checkAffairAndLock4NewColJson** | **缺失** |
| 6 | saveOrUpdate | saveOrUpdate |
| 7 | submitFormData | **缺失** |

### 缺失步骤
1. **checkAffairAndLock4NewColJson**: 保存前必须调用，用于检查并锁定协同实例
2. **submitFormData**: 保存后必须调用，用于提交协同表单

---

## 完整流程检查清单

- [ ] 1. 登录获取有效 Cookie
- [ ] 2. 获取 CollaborationInfo (包含 colMainData, workflow_definition, comment_deal 等)
- [ ] 3. 调用 createOrEdit 获取表单初始数据
- [ ] 4. 构建 saveEntity
- [ ] 5. 调用 checkAffairAndLock4NewColJson
- [ ] 6. 调用 saveOrUpdate 保存表单
- [ ] 7. 调用 submitFormData 提交协同
