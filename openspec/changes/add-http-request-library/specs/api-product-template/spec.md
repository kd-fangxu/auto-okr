## ADDED Requirements

### Requirement: 产品模板 API SHALL 提供完整的 CRUD 操作

系统 SHALL 提供产品模板的创建、查询、更新、删除、状态变更等接口，覆盖全部 12 个后端接口。

#### Scenario: 分页查询产品模板
- **WHEN** 调用 `productTemplate.page({ status: '1', param: '关键词' })`
- **THEN** 返回 `PageProductTemplateVO` 类型数据，包含 content 数组和分页信息

#### Scenario: 创建产品模板
- **WHEN** 调用 `productTemplate.create({ templateName, refAgencyId, refAgencyName, templateDesc })`
- **THEN** 发送 POST 请求到 `/saas/config/product-template/template`

#### Scenario: 删除产品模板
- **WHEN** 调用 `productTemplate.delete(templateId)`
- **THEN** 发送 GET 请求到 `/saas/config/product-template/deleteTemplate/{templateId}`

#### Scenario: 改变模板状态
- **WHEN** 调用 `productTemplate.changeStatus({ templateId, status })`
- **THEN** 发送 POST 请求更新模板启用/禁用状态

### Requirement: 产品模板 API SHALL 提供模块关联管理

系统 SHALL 提供模板与模块、应用、业务类型的关联查询和管理接口。

#### Scenario: 保存模板模块关联
- **WHEN** 调用 `productTemplate.saveModuleApps({ templateId, modules })`
- **THEN** 发送 POST 请求保存模板与业务应用的关联关系

#### Scenario: 加载已启用的引用单位
- **WHEN** 调用 `productTemplate.loadEnabledAgencies()`
- **THEN** 返回已启用引用单位列表

#### Scenario: 加载业务类型
- **WHEN** 调用 `productTemplate.loadBusinessTypes(businessType)`
- **THEN** 返回指定业务类型下的业务类型列表
