## ADDED Requirements

### Requirement: 凭证识别 API SHALL 提供来源文件管理接口

系统 SHALL 提供来源文件的上传、查询、确认、删除、缩略图获取等接口，覆盖凭证识别验证来源文件模块的 7 个接口。

#### Scenario: 分页查询待识别文件
- **WHEN** 调用 `voucherRecog.verifyPage(pageDTO)`
- **THEN** 返回分页的待识别来源文件列表 `PageVoucherRecogVerifyPageVO`

#### Scenario: 单文件上传
- **WHEN** 调用 `voucherRecog.upload(file, { fileName })`
- **THEN** 使用 multipart/form-data 上传，返回 `VoucherRecogVerifyUploadVO`

#### Scenario: 多图片合并 PDF 上传
- **WHEN** 调用 `voucherRecog.mergeUpload(files[], { fileName })`
- **THEN** 将多张图片合并为 PDF 后上传

#### Scenario: 确认预期凭证类型
- **WHEN** 调用 `voucherRecog.confirm({ recId, voucherType })`
- **THEN** 发送 POST 请求确认该来源文件的预期凭证类型

#### Scenario: 获取缩略图
- **WHEN** 调用 `voucherRecog.getThumbnail(recId)`
- **THEN** 返回 base64 编码的缩略图，支持 PNG/JPG/PDF/OFD

#### Scenario: 获取已启用的凭证类型
- **WHEN** 调用 `voucherRecog.getEnabledTypes()`
- **THEN** 返回当前单位已启用的凭证类型列表

### Requirement: 凭证识别 API SHALL 提供核验历史管理接口

系统 SHALL 提供核验任务启动、历史查询、报告查看、提示词管理、日志下载等接口，覆盖 8 个后端接口。

#### Scenario: 开始核验
- **WHEN** 调用 `voucherRecog.startVerify({ sourceRecIdList, promptContent })`
- **THEN** 发起核验任务，返回任务 ID

#### Scenario: 分页查询核验历史
- **WHEN** 调用 `voucherRecog.historyPage(pageDTO)`
- **THEN** 返回分页的核验历史记录

#### Scenario: 查询核验报告
- **WHEN** 调用 `voucherRecog.getReport(historyId)`
- **THEN** 返回核验报告详情 `VoucherRecogHistoryReportVO`

#### Scenario: 保存并重新核验
- **WHEN** 调用 `voucherRecog.savePromptAndReverify(historyId, promptContent)`
- **THEN** 保存提示词并重新发起核验

#### Scenario: 发布提示词到生产
- **WHEN** 调用 `voucherRecog.publishPrompt(historyId)`
- **THEN** 将提示词发布到生产环境（需准确率 > 80%）

#### Scenario: 下载 AI 调用日志
- **WHEN** 调用 `voucherRecog.downloadLog(historyId)`
- **THEN** 触发文件下载，返回 AI 调用日志文件

#### Scenario: 获取文件预览
- **WHEN** 调用 `voucherRecog.getPreview(sourceRecId)`
- **THEN** 返回 base64 编码的文件预览

### Requirement: 凭证识别 API SHALL 提供全局提示词管理接口

系统 SHALL 提供当前用户全局提示词的查询和保存接口。

#### Scenario: 查询全局提示词
- **WHEN** 调用 `voucherRecog.getPrompt()`
- **THEN** 返回当前用户的全局提示词配置

#### Scenario: 保存全局提示词
- **WHEN** 调用 `voucherRecog.savePrompt(promptDTO)`
- **THEN** 保存当前用户的全局提示词
