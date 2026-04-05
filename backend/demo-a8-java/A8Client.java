package cn.iocoder.yudao.module.custom.thirdparty.a8;


import cn.hutool.core.date.DateUtil;
import cn.hutool.core.lang.Assert;
import cn.hutool.core.net.URLEncodeUtil;
import cn.iocoder.yudao.framework.common.util.object.BeanUtils;
import cn.iocoder.yudao.module.custom.thirdparty.a8.constant.A8Constant;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.A8WorkHourItem;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.config.A8UserConfig;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.collaboration.CollaborationInfo;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.res.*;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.save.*;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.save.Content;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.save.res.SaveOrUpdateResult;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.template.TemplateInfo;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.todo.Todo;
import cn.iocoder.yudao.module.custom.thirdparty.a8.enums.A8ErrorCode;
import cn.iocoder.yudao.module.custom.thirdparty.a8.exception.A8Exception;
import cn.iocoder.yudao.module.custom.thirdparty.a8.util.A8LoginUtils;
import cn.iocoder.yudao.module.custom.thirdparty.a8.util.A8TodoUtils;
import cn.iocoder.yudao.module.custom.thirdparty.a8.util.RestTemplateWrapper;
import cn.iocoder.yudao.module.custom.dal.dataobject.reportdetail.ReportDetailDO;
import cn.iocoder.yudao.module.custom.utils.DateUtils;
import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;
import com.alibaba.fastjson.serializer.SerializerFeature;
import org.apache.commons.collections4.CollectionUtils;
import org.apache.commons.lang3.StringUtils;
import org.apache.commons.lang3.time.StopWatch;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Document;
import org.jsoup.nodes.Element;
import org.jsoup.select.Elements;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.RequestEntity;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.HttpComponentsClientHttpRequestFactory;
import org.springframework.web.client.RestTemplate;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.function.BiFunction;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/**
 * @author ZuoBro
 * @date 2024/11/27
 */
public class A8Client {
    private static final Logger LOGGER = LoggerFactory.getLogger(A8Client.class);
    private static String a8Url = "http://120.35.0.67:28101";
    /**
     * 是否自动忽略推送警告
     */
    private static boolean autoIgnorePushWarning;
    private static final RestTemplateWrapper REST_TEMPLATE_WRAPPER;

    static {
        final HttpComponentsClientHttpRequestFactory requestFactory = new HttpComponentsClientHttpRequestFactory();
        requestFactory.setConnectTimeout(5000);
        requestFactory.setReadTimeout(120000);
        REST_TEMPLATE_WRAPPER = new RestTemplateWrapper(new RestTemplate(requestFactory));
    }

    /**
     * a8系统一天的工作时长（小时）
     */
    private static final Integer A8_HORS_OF_DAY = 8;
    /**
     * 系统预设模板id
     */
    public static final String A8_SYSTEM_TEMPLATE_ID = "6207023474915167786";
    /**
     * 工时报表 rightId
     */
    public static final String A8_RIGHT_ID = "2347691809210188539.-1900397636481823472_2471550285259033538.8156955229971566454";

    /**
     * 工时明细默认任务类型
     */
    private static final String DEFAULT_JOB_TYPE_NAME = "开发";

    public A8Client(String a8Url) {
        this(a8Url, false);
    }

    public A8Client(String a8Url, boolean autoIgnorePushWarning) {
        if (StringUtils.isNotEmpty(a8Url)) {
            A8Client.a8Url = a8Url;
        }
        A8LoginUtils.setA8Url(a8Url);
        A8TodoUtils.setA8Url(a8Url);
        A8Client.autoIgnorePushWarning = autoIgnorePushWarning;
    }


    /**
     * 发送或暂存a8工时草稿
     *
     * @param a8UserConfig                       a8用户配置
     * @param categoryToA8JobTypeContrastMap 工作分类-问题类别和a8任务类型对照Map
     * @param reportDetailDOList                 工时明细
     * @param reportSummary                      总体内容
     * @param saveAsDraft                        是否存为草稿
     * @param confirmed                          是否已确认（若规则校验存在警告，需要确认后再推送）
     */
    public void sendReport(A8UserConfig a8UserConfig, Map<String, String> categoryToA8JobTypeContrastMap, List<ReportDetailDO> reportDetailDOList, String reportSummary, boolean saveAsDraft, boolean confirmed) {
        final String userName = a8UserConfig.getUserName();
        final String password = a8UserConfig.getPassword();
        checkUserInfo(userName, password);
        Assert.notBlank(a8UserConfig.getTemplateId(), "A8系统工时模板ID不能为空");

        // 若未确认但存在配置自动确认，则自动确认
        confirmed = confirmed || autoIgnorePushWarning;

        // 登录或获取可用用户cookie
        final StopWatch stopWatch = new StopWatch();
        stopWatch.start();
        final String cookie;
        try {
            cookie = A8LoginUtils.loginWithCache(userName, password);
        } catch (Exception e) {
            throw new RuntimeException("A8系统账号登录失败", e);
        }


        final String templateId = a8UserConfig.getTemplateId();

        // 是否来自自定义模板，这里都是使用自定义模板，预留位置
//        final boolean fromCustomTemplate = isFromCustomTemplate(templateId);
        // 获取CollaborationInfo，表单信息和流程提交信息
        final CollaborationInfo collaborationInfo = getCollaborationInfo(templateId, cookie);

        // 通过模板创建并获取表单详细信息
        final A8WorkFormCreateResEntity createResEntity = getCreateDetailByTemplateId(templateId, cookie);

        // 组装表单数据
        final A8WorkFormSaveEntity saveEntity = buildSaveEntity(collaborationInfo, createResEntity, templateId, categoryToA8JobTypeContrastMap, reportDetailDOList, reportSummary, saveAsDraft, confirmed , cookie);

        // 保存表单数据
        // 检查事务
        checkAffairAndLock4NewColJson(collaborationInfo, cookie);
        // 保存
        final SaveOrUpdateResult saveResult = saveOrUpdate(saveEntity, cookie);

        // 提交表单数据(保存草稿或提交)
        submitFormData(collaborationInfo, saveEntity, saveResult, cookie);

        stopWatch.stop();
        LOGGER.info("本次提交工时报告耗时：{}ms", stopWatch.getTime());
    }

    public List<TemplateInfo> getUserTemplateList(A8UserConfig a8UserConfig) {
        final String userName = a8UserConfig.getUserName();
        final String password = a8UserConfig.getPassword();
        checkUserInfo(userName, password);

        final String cookie = A8LoginUtils.login(userName, password);

        final String htmlContent = REST_TEMPLATE_WRAPPER.getForString(a8Url + "/seeyon/template/template.do?method=templateChoose&category=1,2,66&accountId=", cookie);
        if (StringUtils.isEmpty(htmlContent)) {
            LOGGER.error("获取模板列表失败，html内容为空");
            throw new RuntimeException("获取模板列表失败");
        }
        final Pattern pattern = Pattern.compile("(\\$\\.ctx\\.fillmaps\\s*=\\s*((?=\\{)[^;]+));");
        final Matcher matcher = pattern.matcher(htmlContent);
        String templateMapsStr = null;
        if (matcher.find()) {
            templateMapsStr = matcher.group(2);
        } else {
            LOGGER.error("获取模板列表失败，html内容：{}", htmlContent);
            throw new RuntimeException("获取模板列表失败");
        }
        // 解析
        final JSONObject parsed = JSON.parseObject(templateMapsStr);
        final JSONArray nodes = parsed.getJSONArray("tree");
        Map<String, List<JSONObject>> childrenMap = new LinkedHashMap<>();
        String categoryId = null;
        for (Object node : nodes) {
            final JSONObject nodeJson = (JSONObject) node;
            final String pId = nodeJson.getString("pId");
            if (StringUtils.isNotBlank(pId)) {
                childrenMap.computeIfAbsent(pId, k -> new ArrayList<>()).add(nodeJson);
            }
            if (A8Constant.A8_SYSTEM_TEMPLATE_CATEGORY_NAME.equals(nodeJson.getString("name"))) {
                categoryId = nodeJson.getString("id");
            }
        }
        if (StringUtils.isBlank(categoryId)) {
            throw new RuntimeException("获取模板列表失败：协同模板分类获取失败");
        }
        // 获取pid为协同模板的模板信息
        final List<JSONObject> templateList = childrenMap.get(categoryId);
        if (CollectionUtils.isEmpty(templateList)) {
            return Collections.emptyList();
        }

        return templateList.stream()
                .map(jsonObject -> jsonObject.toJavaObject(TemplateInfo.class))
                .collect(Collectors.toList());

    }

    /**
     * 批量审核所有工时待办事项
     *
     * @param a8UserConfig A8用户配置
     */
    public static void batchApprovalWorkHourTodoList(A8UserConfig a8UserConfig) {
        final String userName = a8UserConfig.getUserName();
        final String password = a8UserConfig.getPassword();
        checkUserInfo(userName, password);

        final String cookie = A8LoginUtils.login(userName, password);

        // 获取所有工时待办事项
        final List<Todo> todoList = A8TodoUtils.getUserWorkHourTodoList(cookie);
        if (CollectionUtils.isEmpty(todoList)) {
            LOGGER.info("[{}]用户暂无待审核事项", userName);
            return;
        }
        // 审核所有事项
        A8TodoUtils.batchApproval(todoList, cookie);
    }

    private static void checkUserInfo(String userName, String password) {
        Assert.notBlank(userName, "A8系统用户名不能为空");
        Assert.notBlank(password, "A8系统密码不能为空");
    }

    /**
     * 提交表单数据(将后端临时数据保存到草稿或直接发送)
     *
     * @param collaborationInfo
     * @param saveEntity         content 的saveType=5,optType="saveAs"时为保存草稿，saveType=1为直接发送
     * @param saveOrUpdateResult
     * @param cookie
     */
    private static void submitFormData(CollaborationInfo collaborationInfo, A8WorkFormSaveEntity saveEntity, SaveOrUpdateResult saveOrUpdateResult, String cookie) {
        final JSONObject workflowDefinition = collaborationInfo.getWorkflowDefinition().clone();
        final JSONObject colMainData = collaborationInfo.getColMainData().clone();
        final JSONObject commentDeal = collaborationInfo.getComment_deal().clone();
        final Content content = saveEntity.getContent();
        Map<String, Object> map = new HashMap<>();
        map.put("workflow_definition", workflowDefinition);
        map.put("assDocDomain", collaborationInfo.getAssDocDomain().clone());
        map.put("attFileDomain", collaborationInfo.getAttFileDomain().clone());
        map.put("colMainData", colMainData);
        map.put("comment_deal", commentDeal);

        // 替换关键数据
        commentDeal.put("moduleId", collaborationInfo.getSummaryId());
        commentDeal.put("content_coll", "");

        colMainData.put("formRecordid", content.getContentDataId());
        colMainData.put("contentSaveId", saveOrUpdateResult.getId());
        colMainData.put("contentDataId", content.getContentDataId());
        colMainData.put("contentTemplateId", content.getContentTemplateId());
        colMainData.put("contentRightId", content.getRightId());
        colMainData.put("contentZWID", saveOrUpdateResult.getId());
        colMainData.put("deadLineDateTime", DateUtil.format(DateUtil.beginOfWeek(Date.from(Instant.now().plus(7, ChronoUnit.DAYS)), true), "yyyy-MM-dd HH:mm"));
        colMainData.put("bodyType", collaborationInfo.getBodyType());

        // 以下是模板默认值（后期可能有变动），实际默认值应从 collaborationInfo 中获取（暂未实现）
        colMainData.put("processTermType", "0");
        colMainData.put("processTermType_select", "0");
        colMainData.put("processTermType_text", "自动终止");
        colMainData.put("processTermTypeCheck", null);

        colMainData.put("importantLevel", "1");
        colMainData.put("importantLevel_select", "1");
        colMainData.put("importantLevel_text", "普通");

        colMainData.put("deadlineTemplate", "2880");
        colMainData.put("deadlineTemplate_select", "2880");
        colMainData.put("deadlineTemplate_text", "2天");

        colMainData.put("colPigeonhole", "1");
        colMainData.put("colPigeonhole_select", "1");
        colMainData.put("colPigeonhole_text", "无");

        colMainData.put("advanceRemind", "0");
        colMainData.put("advanceRemind_select", "0");
        colMainData.put("advanceRemind_text", "无");

        colMainData.put("remindInterval", "2880");

        colMainData.put("mergeIgnoreCommentRequired", null);
        colMainData.put("mergeContentLast", null);
        colMainData.put("mergeAttitudeLast", null);
        colMainData.put("mergeAttitudeDefault", null);
        colMainData.put("canStartMerge", null);
        colMainData.put("canEdit", null);
        colMainData.put("canAnyDealMerge", null);
        colMainData.put("radiopart", null);
        colMainData.put("canTrackWorkFlow", "0");


        boolean saveAsDraft = false;
        String method = "send";
        if ("5".equals(saveEntity.getContent().getSaveType()) && "saveAs".equals(saveEntity.getContent().getOptType())) {
            saveAsDraft = true;
            method = "saveDraft";
            // 保存草稿
            colMainData.put("saveAsFlag", "saveAsDraft");
        }
        // 流程信息补充
        if (saveAsDraft) {
            workflowDefinition.put("toReGo", "");
            workflowDefinition.put("workflow_last_input", "");
            workflowDefinition.put("workflow_node_condition_input", "");
        }

        LOGGER.debug("提交表单数据，提交原始参数：{}", JSON.toJSONString(map, SerializerFeature.MapSortField));
        String formData = "CSRFTOKEN=&_json_params=" + URLEncodeUtil.encode(JSON.toJSONString(map), StandardCharsets.UTF_8);
        // 当前创建表单使用的模板id
        String curTemplateId = colMainData.getString("curTemId");
        String url = a8Url + "/seeyon/collaboration/collaboration.do?method=" + method;
        String referer = String.format(a8Url + "/seeyon/collaboration/collaboration.do?method=newColl&templateId=%s&from=templateNewColl", curTemplateId);
        final String submitResultStr = REST_TEMPLATE_WRAPPER.postFormDataForString(url, cookie, referer, formData);
        final Document document = Jsoup.parse(submitResultStr);
        final Element element = document.selectFirst("body");
        if (element != null && StringUtils.isNotBlank(element.text())) {
            LOGGER.error("表单提交失败，原因：{}", element.text());
            throw new RuntimeException("表单提交失败，原因：" + element.text());
        }
        LOGGER.debug("提交表单数据成功，提交结果：{}", submitResultStr);
    }


    /**
     * 保存表单数据
     *
     * @param saveEntity
     * @param cookie
     * @return
     */
    private static SaveOrUpdateResult saveOrUpdate(A8WorkFormSaveEntity saveEntity, String cookie) {
        String referer = String.format(a8Url + "/seeyon/common/cap4/template/display/pc/form/dist/index.html?_r=v&type=create&rightId=%s&moduleId=%s&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1", A8_RIGHT_ID,
                saveEntity.getContent().getModuleTemplateId());
        final String resultStr = REST_TEMPLATE_WRAPPER.postForString(a8Url + "/seeyon/rest/cap4/form/saveOrUpdate", cookie, referer, saveEntity);
        final JSONObject result = JSON.parseObject(resultStr);
        final JSONObject data = result.getJSONObject("data").getJSONObject("data");
        final Integer success = result.getJSONObject("data").getInteger("success");
        final String code = result.getJSONObject("data").getString("code");
        if (success != 1) {
            LOGGER.error("保存表单数据失败，saveRequestId:{}, 结果：{}", saveEntity.getContent().getRequestId(), resultStr);
            // TODO: 尝试检查是否工时超出导致的报错，待确认具体逻辑
//            if ("3008".equals(code)) {
//                String costTimeValidErrorMsg = getCostTimeValidErrorMsg(saveEntity, cookie);
//                if (StringUtils.isNotBlank(costTimeValidErrorMsg)) {
//                    LOGGER.error("保存表单数据失败: 保存请求ID[%s], 原因：%s", saveEntity.getContent().getRequestId(), costTimeValidErrorMsg);
//                    throw new RuntimeException("保存表单数据失败: 保存请求ID[%s], 原因：工时时长%s");
//                }
//            }

            // 3003为需要进一步确认的，这里自动确认，status=warning,若status=fail则返回校验失败信息（validateResult中获取信息）
            // 3003,当工时描述包含“请假”关键词时会触发A8工时确认检查
            // TODO:
            StringBuilder errMsg = new StringBuilder();
            try {
                final JSONObject errObj = JSON.parseObject(data.getString("validateResult"));
                List<JSONArray> msgsList = new ArrayList<>();
                final JSONArray warnMsg = errObj.getJSONArray("warnMsg");
                if (warnMsg != null) {
                    msgsList.add(warnMsg);
                }
                final JSONArray failMsg = errObj.getJSONArray("failMsg");
                if (failMsg != null) {
                    msgsList.add(failMsg);
                }
                int index = 1;
                for (JSONArray msgArr : msgsList) {
                    for (int i = 0; i < msgArr.size(); i++) {
                        final String tips = msgArr.getJSONObject(i).getString("tips");
                        errMsg.append(index).append("、").append(tips).append("\n");
                        index++;
                    }
                }
            } catch (Exception e) {
                errMsg = new StringBuilder(result.getJSONObject("data").getString("message"));
            }
            // 参与校验规则的关联表单数据已发生变化，立即更新当前表单数据后再尝试提交。
            // 如出现上述错误说明当前保存的模板数据校验规则不适用，可以保存草稿，但要直接发送需要重新创建新模板。
            // 2025-02-14: 若填写的工时明细包含的日期工时已填满且流程已结束或者加上当前填写的超过12小时也会提示这个错误
            final String throwErrMsg = String.format("保存表单数据失败: 保存请求ID[%s], 原因：%s", saveEntity.getContent().getRequestId(), errMsg);
            // 3003为规则校验警告
            if (A8ErrorCode.codeOf(code) == A8ErrorCode.A8_NEED_CONFIRM_ERROR) {
                LOGGER.error(throwErrMsg);
                throw new A8Exception(A8ErrorCode.codeOf(code), errMsg.toString());
            }
            throw new RuntimeException(throwErrMsg);
        }
        return data.getJSONObject("content").toJavaObject(SaveOrUpdateResult.class);
    }


    private CollaborationInfo getCollaborationInfo(String templateId, String cookie) {
        String from = !isFromCustomTemplate(templateId) ? "bizconfig" : "templateNewColl";
        final String htmlContent = REST_TEMPLATE_WRAPPER.getForString(a8Url + "/seeyon/collaboration/collaboration.do?method=newColl&from=" + from + "&templateId=" + templateId, cookie);
        Pattern pattern = Pattern.compile("var\\s+summaryId\\s*=\\s*\"([0-9-]+)\"");
        // summaryId 也是 moduleId
        final String summaryId = getSingleValueByRegexp(htmlContent, "summaryId", pattern);

        pattern = Pattern.compile("var\\s+formRecordid\\s*=\\s*\"([0-9-]+)\"");
        final String formRecordId = getSingleValueByRegexp(htmlContent, "formRecordid", pattern);

        pattern = Pattern.compile("var\\s+formAppid\\s*=\\s*'([0-9-]+)'");
        final String formAppId = getSingleValueByRegexp(htmlContent, "formAppid", pattern);

        // matchRequestToken
        pattern = Pattern.compile("var\\s+matchRequestToken\\s*=\\s*'([^']+)'");
        final String matchRequestToken = getSingleValueByRegexp(htmlContent, "matchRequestToken", pattern);

        // bodyType
        pattern = Pattern.compile("var\\s+bodyType\\s*=\\s*'([^']+)'");
        final String bodyType = getSingleValueByRegexp(htmlContent, "bodyType", pattern);

        final CollaborationInfo collaborationInfo = new CollaborationInfo();
        collaborationInfo.setSummaryId(summaryId);
        collaborationInfo.setFormRecordId(formRecordId);
        collaborationInfo.setFormAppId(formAppId);
        collaborationInfo.setBodyType(bodyType);


        final Document document = Jsoup.parse(htmlContent);

        Set<String> nullToFalseStrKeys = new HashSet<String>() {{
            add("toReGo");
            add("workflow_last_input");
        }};
        // workflow_definition
        final JSONObject workflowDefinition = getFinalSubmitBaseItemInfoFromHtmlContent(document, "#workflow_definition", (id, value) -> nullToFalseStrKeys.contains(id) ? "false" : value);
        workflowDefinition.put("workflow_node_condition_input", "{\"matchRequestToken\":\"" + matchRequestToken + "\"}");
        collaborationInfo.setWorkflowDefinition(workflowDefinition);

        // colMainData
        final JSONObject colMainData = getFinalSubmitBaseItemInfoFromHtmlContent(document, "#colMainData", (id, value) -> nullToFalseStrKeys.contains(id) ? "false" : value);
        collaborationInfo.setColMainData(colMainData);

        // comment_deal
        final JSONObject comment_deal = getFinalSubmitBaseItemInfoFromHtmlContent(document, "#comment_deal", (id, value) -> nullToFalseStrKeys.contains(id) ? "false" : value);
        collaborationInfo.setComment_deal(comment_deal);

        // attFileDomain
        final JSONArray attFileDomain = new JSONArray();
        collaborationInfo.setAttFileDomain(attFileDomain);

        // assDocDomain
        final JSONArray assDocDomain = new JSONArray();
        collaborationInfo.setAssDocDomain(assDocDomain);

        LOGGER.debug("获取到collaboration信息：{}", JSON.toJSONString(collaborationInfo));
        return collaborationInfo;
    }

    private String getSingleValueByRegexp(String htmlContent, String name, Pattern pattern) {
        Matcher matcher = pattern.matcher(htmlContent);
        if (matcher.find()) {
            return matcher.group(1);
        }
        throw new RuntimeException("未找到" + name);
    }


    private JSONObject getFinalSubmitBaseItemInfoFromHtmlContent(Document document, String itemCssQuery, BiFunction<String, String, String> valueConverter) {
        System.out.println("\n\n" + itemCssQuery + ": \n");
        final JSONObject itemObj = new JSONObject();
        final Elements workflowDefinition = document.select(itemCssQuery);
        if (CollectionUtils.isEmpty(workflowDefinition)) {
            return itemObj;
        }
        final Element element = workflowDefinition.get(0);
        final Elements itemContents = element.select("input");
        if (CollectionUtils.isEmpty(itemContents)) {
            return itemObj;
        }
        for (Element input : itemContents) {
            final String value = input.attr("value");
            final String id = input.id();
            if (StringUtils.isEmpty(id)) {
                continue;
            }
            itemObj.put(id, valueConverter.apply(id, value));
        }
        return itemObj;
    }


    /**
     * 检查事务并加锁
     *
     * @param collaborationInfo
     * @param cookie
     * @return
     */
    private static String checkAffairAndLock4NewColJson(CollaborationInfo collaborationInfo, String cookie) {
        final RestTemplate restTemplate = REST_TEMPLATE_WRAPPER.getRestTemplate();
        final RequestEntity<String> requestEntity = RequestEntity.post(a8Url + "/seeyon/ajax.do?method=ajaxAction&managerName=colManager&rnd=" + Math.abs(new SecureRandom().nextInt()))
                .contentType(MediaType.APPLICATION_FORM_URLENCODED)
                .header(HttpHeaders.COOKIE, cookie)
                .body(String.format("managerMethod=checkAffairAndLock4NewColJson&arguments=%s", URLEncodeUtil.encode(String.format("[\"%s\",\"false\"]", collaborationInfo.getSummaryId()))));
        final ResponseEntity<String> responseEntity = restTemplate.exchange(requestEntity, String.class);
        if (!responseEntity.getStatusCode().is2xxSuccessful()) {
            throw new RuntimeException("请求失败，状态码：" + responseEntity.getStatusCode().value());
        }
        return responseEntity.getBody();
    }

    /**
     * 新增行
     *
     * @param collaborationInfo 表单信息
     * @param saveEntity        当前需要保存的内容
     * @param views             创建时返回的views信息
     * @param cookie            cookie
     * @return
     */
    private static String addFormsonRow(CollaborationInfo collaborationInfo, A8WorkFormSaveEntity saveEntity, Views views, String cookie) {
        Map<String, Object> map = new LinkedHashMap<>();
        map.put("formId", collaborationInfo.getFormAppId());
        map.put("formMasterId", saveEntity.getContent().getContentDataId());
        final List<Formson_0472> formson0472 = saveEntity.getFormson_0472();
        // 追加
        map.put("preRecordId", formson0472.get(formson0472.size() - 1).getId());
        map.put("rightId", views.getRightId());
        // 传空值，否则新增不了
        map.put("recordIds", new String[]{""});
        map.put("tableName", "formson_0472");
        map.put("type", "add");
        map.put("mergeData", saveEntity);
        final String data = REST_TEMPLATE_WRAPPER.postForString(a8Url + "/seeyon/rest/cap4/form/addOrDelDataSubBean", cookie, map);
        final JSONObject parsed = JSON.parseObject(data);
        final Integer success = parsed.getJSONObject("data").getInteger("success");
        if (success != 1) {
            throw new RuntimeException("添加行失败：" + data);
        }
        return parsed.getJSONObject("data").getJSONObject("data").getJSONObject("tableData").getJSONObject("formson_0472")
                .getJSONArray("add")
                .getJSONObject(0)
                .getString("recordId");
    }

    /**
     * 绑定工时条目和参与任务关系
     *
     * @param saveEntity 当前需要保存的内容
     * @param views      创建时返回的views信息
     * @param rowDataId  行数据id
     * @param cookie     cookie
     */
    private static void bindJobRelationDataForNewRow(A8WorkFormSaveEntity saveEntity, Views views, String rowDataId, String jobRelationShipId, String cookie) {
        // 绑定工时条目 field0012
        Map<String, Object> map = new LinkedHashMap<>();
        map.put("conditions", new String[]{});
        map.put("fromDataId", saveEntity.getContent().getContentDataId());
        map.put("fromRecordId", rowDataId);
        map.put("fromRelationAttr", "field0012");
        map.put("isInit", "1");
        map.put("isMainSelecter", "0");
        map.put("page", 1);
        // (负责任务：559699410911775768， 参与任务：3568650021832772408)
        map.put("relationShipId", jobRelationShipId);
        map.put("selectedMasterDataId", "");
        map.put("templateId", saveEntity.getContent().getContentTemplateId());
        map.put("mergeData", saveEntity);
        final String formRelationDatasStr = REST_TEMPLATE_WRAPPER.postForString(a8Url + "/seeyon/rest/cap4/form/getFormRelationDatas", cookie, map);
        final JSONObject parsed = JSON.parseObject(formRelationDatasStr);
        final String resultCode = parsed.getJSONObject("data").getString("code");
        if (!"2000".equals(resultCode)) {
            throw new RuntimeException("获取关联数据失败：" + formRelationDatasStr);
        }
        // 关联数据详情，若找不到（为空）说明当前用户当前无模板关联数据权限，需要在A8系统处理，若模板工时条目关联任务发生变更则更新模板即可
        final JSONArray relationDatas = parsed.getJSONObject("data").getJSONArray("data");
        if (CollectionUtils.isEmpty(relationDatas)) {
            throw new RuntimeException("工时条目关联数据详情未找到，请检查个人参与/负责任务是否正常，如无法选择任务请联系A8系统管理员处理后重试！");
        }

        // 组装绑定数据
        Map<String, Object> bindData = new LinkedHashMap<>();
        bindData.put("fromDataId", saveEntity.getContent().getContentDataId());
        bindData.put("fromRecordId", rowDataId);
        bindData.put("formRightId", views.getRightId());
        bindData.put("mergeData", saveEntity);
        // (负责任务：559699410911775768， 参与任务：3568650021832772408)
        bindData.put("relationShipId", jobRelationShipId);
        bindData.put("selectDatas", relationDatas);
        bindData.put("selectRecordIds", new LinkedHashMap<String, String>() {{
            put("formson_0472", rowDataId);
        }});

        final String bindResultStr = REST_TEMPLATE_WRAPPER.postForString(a8Url + "/seeyon/rest/cap4/form/dealSelectedRelationData", cookie, bindData);
        final JSONObject bindResult = JSON.parseObject(bindResultStr);
        final Integer bindResultSuccess = bindResult.getJSONObject("data").getInteger("success");
        if (bindResultSuccess != 1) {
            throw new RuntimeException("绑定数据失败：" + bindResultStr);
        }
    }

    /**
     * 删除行
     *
     * @param collaborationInfo
     * @param saveEntity
     * @param views
     * @param deleteRecordId
     * @param cookie
     */
    private static void deleteFormsonRow(CollaborationInfo collaborationInfo, A8WorkFormSaveEntity saveEntity, Views views, String deleteRecordId, String cookie) {
        Map<String, Object> map = new LinkedHashMap<>();
        map.put("formId", collaborationInfo.getFormAppId());
        map.put("formMasterId", saveEntity.getContent().getContentDataId());
        map.put("preRecordId", deleteRecordId);
        map.put("rightId", views.getRightId());
        map.put("recordIds", new String[]{deleteRecordId});
        map.put("tableName", "formson_0472");
        map.put("type", "delete");
        map.put("mergeData", saveEntity);
        final String data = REST_TEMPLATE_WRAPPER.postForString(a8Url + "/seeyon/rest/cap4/form/addOrDelDataSubBean", cookie, map);
        final JSONObject parsed = JSON.parseObject(data);
        final Integer success = parsed.getJSONObject("data").getInteger("success");
        if (success != 1) {
            throw new RuntimeException("删除行失败：" + data);
        }
        LOGGER.debug("删除行结果：{}", data);
    }

    private boolean isFromCustomTemplate(String templateId) {
        return !A8_SYSTEM_TEMPLATE_ID.equals(templateId);
    }

    private A8WorkFormCreateResEntity getCreateDetailByTemplateId(String templateId, String cookie) {
        Map<String, Object> map = new HashMap<>();

        map.put("_r", "v");
        map.put("type", "create");
        map.put("rightId", A8_RIGHT_ID);
        map.put("moduleId", templateId);
        map.put("subState", "");
        map.put("isSubFlow", "false");
        map.put("moduleType", "1");
        map.put("sourceType", "");
        map.put("sourceId", "");
        map.put("nocache", "1");
        map.put("operateType", "0");
        map.put("forceDb", true);

        final String data = REST_TEMPLATE_WRAPPER.postForString(a8Url + "/seeyon/rest/cap4/form/createOrEdit", cookie, map);
        A8WorkFormCreateResEntity createResEntity = JSON.parseObject(data, A8WorkFormCreateResEntity.class);
        if (!"200".equals(createResEntity.getData().getCode())) {
            throw new RuntimeException("获取模板创建信息失败：" + data);
        }
        LOGGER.debug("获取模板创建信息：{}", JSONObject.toJSONString(createResEntity));
        return createResEntity;
    }

    /**
     * 构建保存数据实体
     *
     * @param collaborationInfo
     * @param createResEntity
     * @param categoryToA8JobTypeContrastMap 工作分类-问题类别和a8任务类型对照Map
     * @param reportDetailDOList
     * @param reportSummary
     * @param saveAsDraft        是否保存为草稿
     * @param cookie
     * @return
     */
    private A8WorkFormSaveEntity buildSaveEntity(CollaborationInfo collaborationInfo, A8WorkFormCreateResEntity createResEntity, String templateId, Map<String, String> categoryToA8JobTypeContrastMap, List<ReportDetailDO> reportDetailDOList, String reportSummary, boolean saveAsDraft, boolean confirmed, String cookie) {
        final DataDetail dataDetail = createResEntity.getData().getData();
        final TableInfo tableInfo = dataDetail.getTableInfo();
        final Views views = dataDetail.getViews().stream().filter(view -> view.getViewId().equals(dataDetail.getViewInfo().getViewId()))
                .findFirst()
                .orElseThrow(() -> new RuntimeException("找不到View信息！"));

        final A8WorkFormSaveEntity saveEntity = new A8WorkFormSaveEntity();
        // 从响应content转换为保存的content类型
        final cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.res.Content createResContent = dataDetail.getContent();
        final Content content = JSONObject.parseObject(JSONObject.toJSONString(createResContent), Content.class);


        // formmain_0471 数据构造
        final FieldInfo resFieldInfo = tableInfo.getFormmain().getFieldInfo();

        // 默认值
        content.setIsMerge("1");
        // 此处NeedCheckRule配置未0可以取消warning的规则检查（比如工时存在“请假”关键词时需要确认）
        // 保存为草稿时，不检查规则
        content.setNeedCheckRule(saveAsDraft ? "0" : (confirmed ? "0" : "1"));
        content.setNeedSn("0");
        content.setNeedCheckCustom("1");
        // 默认的标题格式，可自定义
        content.setTitle("工时报告-{项目名称}-{报告内容}-{填报人}-{填报日期}");
        if (saveAsDraft) {
            content.setSaveType("5");
            content.setOptType("saveAs");
        } else {
            // saveType=1是发送，此时不需要OptType
            content.setSaveType("1");
        }

        content.setCheckNull(saveAsDraft ? "0" : "1");


        // 此处使用个人模板id
        content.setModuleTemplateId(templateId);
        content.setModuleId(collaborationInfo.getSummaryId());
        saveEntity.setContent(content);
        LOGGER.debug("保存数据构造 content：{}", JSONObject.toJSONString(content));


        // 主表
        final Formmain_0471 formmain0471 = new Formmain_0471();
        // 表单标题
        formmain0471.setField0039(resFieldInfo.getField0039().getValue());
        // 填报人
        formmain0471.setField0002(resFieldInfo.getField0002().getValue());
        // 填报日期 yyyy-MM-dd
        formmain0471.setField0001(DateUtils.formatNow());
        // 填报人工号
        formmain0471.setField0085(resFieldInfo.getField0085().getValue());
        // 单据编号
        formmain0471.setField0019("");
        // 填报人部门归属
        formmain0471.setField0087(resFieldInfo.getField0087().getValue());
        // 填写提示
        // 2026-04-01：校验规则变更 {填写提示} 需要等于 空值 ，故置空
//        formmain0471.setField0052(resFieldInfo.getField0052().getValue());
        formmain0471.setField0052("");
        // 是否项目工时，字典id
        formmain0471.setField0158(resFieldInfo.getField0158().getValue());
        // 项目编号
        formmain0471.setField0020(resFieldInfo.getField0020().getValue());
        // 项目相关都需要额外获取，这里通过模板创建可以从创建响应数据获取
        // 项目名称-额外取
        formmain0471.setField0003(resFieldInfo.getField0003().getValue());
        // 项目隶属部门，额外取
        formmain0471.setField0075(resFieldInfo.getField0075().getValue());
        // 项目状态，已立项，额外取
        formmain0471.setField0044(resFieldInfo.getField0044().getValue());
        // 项目经理 field0079，额外取
        formmain0471.setField0079(resFieldInfo.getField0079().getValue());
        // 项目类型,额外
        formmain0471.setField0081(resFieldInfo.getField0081().getValue());
        // 项目总监,额外，用户id
        formmain0471.setField0130(resFieldInfo.getField0130().getValue());
        // 项目角色,额外取
        formmain0471.setField0102(resFieldInfo.getField0102().getValue());
        // 总工时,子表和，本次提交的总工时
        formmain0471.setField0028(resFieldInfo.getField0028().getValue());
        // 工时标题, 2024-12-09：经验证，支持输入英文字符4000，中文字符 1333 - UTF-8
        formmain0471.setField0004(reportSummary);
        // 提示
        formmain0471.setField0106(resFieldInfo.getField0106().getValue());

        saveEntity.setFormmain_0471(formmain0471);

        // 提前补充默认数据
        final PageInfo pageInfo = new PageInfo();
        final Formson_0472PageInfo formson0472PageInfo = new Formson_0472PageInfo();
        formson0472PageInfo.setPage(1);
        formson0472PageInfo.setSize(20);
        formson0472PageInfo.setFilterFields(Collections.emptyList());
        formson0472PageInfo.setSortFields(Collections.emptyList());
        pageInfo.setFormson_0472(formson0472PageInfo);

        saveEntity.setPageInfo(pageInfo);
        saveEntity.setAttachments(Collections.emptyList());

        // 日工时
        List<Formson_0472> formson_0472List = new ArrayList<>();
        saveEntity.setFormson_0472(formson_0472List);

        // 创建工时，绑定条目
        final Formson resFormson = dataDetail.getTableInfo().getFormson().stream().filter(item -> "formson_0472".equals(item.getTableName())).findFirst().orElseThrow(() -> new RuntimeException("未找到模板表单数据！"));

        // 这里模板规定最多只有两条数据，不视为分页数据
        final List<PageDataItems> items = resFormson.getPageData().getItems();
        if (CollectionUtils.isEmpty(items)) {
            // 定义的模板至少有一条工时条目
            throw new RuntimeException("模板工时条目为空！");
        }

        // 获取任务名称关联关系id (负责任务：559699410911775768， 参与任务：3568650021832772408)，从第一条工时条目取
        final PageDataItems firstItem = resFormson.getPageData().getItems().get(0);
        final String relationData = firstItem.getField0012().getRelationData();
        LOGGER.debug("工时条目任务关联关系数据：{}", relationData);
        String jobRelationShipId = null;
        if (StringUtils.isNotEmpty(relationData)) {
            // 反序列化
            final PageDataItemFieldRelationData pageDataItemFieldRelationData = JSON.parseObject(relationData, PageDataItemFieldRelationData.class);
            jobRelationShipId = pageDataItemFieldRelationData.getRelationShipId();
        }
        if (StringUtils.isEmpty(jobRelationShipId)) {
            throw new RuntimeException("未获取到工时条目任务关联关系id！");
        }

        for (PageDataItems item : items) {
            final Formson_0472 formson0472 = new Formson_0472();
            formson0472.setId(item.getRecordId());
            formson0472.setGroupSort(item.getGroupSort());
            // 序号
            formson0472.setField0010(item.getField0010().getValue());
            // 2025-10-28: A8系统工时表单弃用了“工时来源”字段
//            // 工时来源 - 项目工作，枚举
//            formson0472.setField0124(item.getField0124().getValue());
            // 任务类型 - 开发，枚举
            formson0472.setField0134(item.getField0134().getValue());
            // 任务名称 - (此处从模板获取，非模板创建需额外从任务详细信息获取)
            formson0472.setField0012(item.getField0012().getValue());
            // 计划完成日期 - yyyy-MM-dd - (此处从模板获取，非模板创建需额外从任务详细信息获取)
            formson0472.setField0168(item.getField0168().getShowValue());
            // 任务完成比 field0160
            formson0472.setField0160(item.getField0160().getValue());
            // 2025-10-28: A8系统工时表单弃用了“计划任务工时”字段
//            // 计划任务工时 field0082 可为空
//            formson0472.setField0082(item.getField0082().getValue());
            // 实际任务工时 field0166 可为空
            formson0472.setField0166(item.getField0166().getValue());
            // 工时日期 field0049 yyyy-MM-dd
            formson0472.setField0049(item.getField0049().getShowValue());
            // 当日已投入工时 field0127
            formson0472.setField0127(item.getField0127().getValue());
            // 本次投入工时
            formson0472.setField0053(item.getField0053().getValue());
            // 投入人天 field0152, 一天8小时
            formson0472.setField0152(item.getField0152().getValue());
            // 工时描述 field0064
            formson0472.setField0064(item.getField0064().getValue());

            // 成果 field0027
            formson0472.setField0027(item.getField0027().getValue());
            formson_0472List.add(formson0472);
        }
        // 获取任务类型枚举
        final List<Enums> jobTypeEnums = items.get(0).getField0134().getEnums();
        // 转换为[任务类型名称->任务类型id]映射
        Map<String, String> jobTypeNameIdMap = jobTypeEnums.stream()
                .collect(Collectors.toMap(Enums::getShowValue, Enums::getId));

        // 判断是否删减工时条目
        // 按工作类别和activity_date聚合
        final List<A8WorkHourItem> mergedA8WorkHourItemList = mergeReportDetail(reportDetailDOList, jobTypeNameIdMap, categoryToA8JobTypeContrastMap);

        final A8WorkFormSaveEntity transferredSaveEntity = transferReportDetailDOListToFormson(collaborationInfo, saveEntity, views, jobTypeNameIdMap, categoryToA8JobTypeContrastMap, jobRelationShipId, mergedA8WorkHourItemList, reportSummary, cookie);
        LOGGER.debug("转换工时信息，最终保存内容：{}", JSON.toJSONString(transferredSaveEntity));
        return transferredSaveEntity;
    }

    /**
     * 合并工时条目,按工时日期、工作类别和问题类别对照结果聚合
     *
     * @param reportDetailDOList
     * @param jobTypeNameIdMap
     * @return
     */
    private static List<A8WorkHourItem> mergeReportDetail(List<ReportDetailDO> reportDetailDOList, Map<String, String> jobTypeNameIdMap, Map<String, String> categoryToA8JobTypeContrastMap) {
        List<A8WorkHourItem> result = new ArrayList<>();
        reportDetailDOList.stream()
                .collect(Collectors.groupingBy(item -> DateUtils.formatDate(item.getActivityDate()) + getJobTypeIdByWorkCategory(jobTypeNameIdMap, categoryToA8JobTypeContrastMap, item.getWorkCategory(), item.getProblemCategory())))
                .forEach((key, value) -> {
                    final A8WorkHourItem item = new A8WorkHourItem();
                    final ReportDetailDO reportDetailDO = value.get(0);
                    item.setActivityDate(reportDetailDO.getActivityDate());
                    item.setJobTypeId(getJobTypeIdByWorkCategory(jobTypeNameIdMap, categoryToA8JobTypeContrastMap, reportDetailDO.getWorkCategory(), reportDetailDO.getProblemCategory()));

                    BigDecimal costTime = BigDecimal.ZERO;
                    StringBuilder workContentList = new StringBuilder();
                    for (int i = 0; i < value.size(); i++) {
                        final ReportDetailDO tmp = value.get(i);
                        // 耗时合计
                        costTime = costTime.add(tmp.getCostTime());
                        // 工时描述合并
                        workContentList.append(i + 1)
                                .append("、")
                                // 工时条目详情使用workContent+remark内容填充
                                .append(StringUtils.isNotEmpty(tmp.getJiraJobCode()) ? "[" + tmp.getJiraJobCode() + "] " : "")
                                .append(tmp.getWorkContent())
                                .append(StringUtils.isBlank(tmp.getRemark()) ? "" : "\n" + tmp.getRemark());
                        if (i < value.size() - 1) {
                            workContentList.append("\n\n");
                        }
                    }
                    item.setCostTime(costTime);
                    item.setDescription(workContentList.toString());
                    result.add(item);
                });
        return result.stream()
                .sorted(Comparator.comparing(A8WorkHourItem::getActivityDate))
                .collect(Collectors.toList());
    }


    /**
     * 报表详情转换为a8工时条目数据（动态新增、删除模板工时条目，使用第一条条目作为模板）
     *
     * @param collaborationInfo
     * @param saveEntity
     * @param views
     * @param jobTypeNameIdMap
     * @param workCategoryToA8JobTypeContrastMap
     * @param a8WorkHourItemList
     * @param reportSummary
     * @param cookie
     * @return
     */
    private static A8WorkFormSaveEntity transferReportDetailDOListToFormson(CollaborationInfo collaborationInfo, A8WorkFormSaveEntity saveEntity, Views views, Map<String, String> jobTypeNameIdMap, Map<String, String> workCategoryToA8JobTypeContrastMap, String jobRelationShipId, List<A8WorkHourItem> a8WorkHourItemList, String reportSummary, String cookie) {
        // 预处理工时数据，计算每天投入总工时
        Map<String, BigDecimal> dayCostTimeMap = new LinkedHashMap<>();
        for (A8WorkHourItem a8WorkHourItem : a8WorkHourItemList) {
            final String date = DateUtils.formatDate(a8WorkHourItem.getActivityDate());
            final BigDecimal totalCostOfDay = dayCostTimeMap.getOrDefault(date, BigDecimal.ZERO);
            dayCostTimeMap.put(date, totalCostOfDay.add(a8WorkHourItem.getCostTime()));
        }
        // 计算本次提交的总工时
        final BigDecimal totalCostTime = dayCostTimeMap.values().stream().reduce(BigDecimal.ZERO, BigDecimal::add);

        // 保存的表单信息
        final Formmain_0471 formmain0471 = saveEntity.getFormmain_0471();
        final List<Formson_0472> formson0472 = saveEntity.getFormson_0472();
        // 获取首条工时条目作为后续新增条目的模板
        final Formson_0472 itemTemplate = formson0472.get(0);

        // 修改主表内容
        // 工时标题
        formmain0471.setField0004(reportSummary);
        // 合计工时
        formmain0471.setField0028(totalCostTime.toString());


        // 模板已创建的条目数量
        final int createdRowSize = formson0472.size();
        // 检查是否需要删除多余的条目
        if (a8WorkHourItemList.size() < createdRowSize) {
            int currentRowSize = createdRowSize;
            // 删除多余的条目
            while (currentRowSize > a8WorkHourItemList.size()) {
                // 删除末尾条目
                int removeItemIndex = currentRowSize - 1;
                final Formson_0472 preDeleteItem = formson0472.get(removeItemIndex);
                deleteFormsonRow(collaborationInfo, saveEntity, views, preDeleteItem.getId(), cookie);
                currentRowSize--;
                formson0472.remove(removeItemIndex);
            }
        }
        for (int i = 0; i < a8WorkHourItemList.size(); i++) {
            if (i > createdRowSize - 1) {
                // 模板创建的条目不足，新增
                final String rowDataId = addFormsonRow(collaborationInfo, saveEntity, views, cookie);
                // 绑定参与任务关系数据
                bindJobRelationDataForNewRow(saveEntity, views, rowDataId, jobRelationShipId, cookie);
                // 拷贝值
                final Formson_0472 newItem = BeanUtils.toBean(itemTemplate, Formson_0472.class);
                newItem.setId(rowDataId);
                formson0472.add(newItem);
            }
            Formson_0472 item = formson0472.get(i);
            // 修改工时数据
            // 当日已投入工时
            final A8WorkHourItem a8WorkHourItem = a8WorkHourItemList.get(i);
            final BigDecimal dayCostTime = dayCostTimeMap.get(DateUtils.formatDate(a8WorkHourItem.getActivityDate()));
            item.setField0127(dayCostTime.toString());
            // 任务类型
            item.setField0134(a8WorkHourItem.getJobTypeId());
            // 本次投入工时
            item.setField0053(a8WorkHourItem.getCostTime().toString());
            // 投入人天
            item.setField0152(a8WorkHourItem.getCostTime().divide(new BigDecimal(A8_HORS_OF_DAY), 2, RoundingMode.UP).toString());
            // 工时描述
            item.setField0064(a8WorkHourItem.getDescription());
            // 工时日期
            item.setField0049(DateUtils.formatDate(a8WorkHourItem.getActivityDate()));
        }
        return saveEntity;
    }

    /**
     * 根据工作类别获取任务类型id
     *
     * @param jobTypeNameIdMap
     * @param categoryToA8JobTypeContrastMap 工作分类-问题类别和a8任务类型对照Map
     * @param workCategory
     * @return
     */
    private static String getJobTypeIdByWorkCategory(Map<String, String> jobTypeNameIdMap, Map<String, String> categoryToA8JobTypeContrastMap, String workCategory, String problemCategory) {
        final String jobTypeName = categoryToA8JobTypeContrastMap.get(workCategory + "-" + problemCategory);
        if (StringUtils.isNotEmpty(jobTypeName)) {
            // 任务id
            final String jobTypeId = jobTypeNameIdMap.get(jobTypeName);
            // 若能获取到则直接返回
            if (StringUtils.isNotEmpty(jobTypeId)) {
                return jobTypeId;
            }
        }
        final String defaultJobTypeId = jobTypeNameIdMap.get(DEFAULT_JOB_TYPE_NAME);
        if (defaultJobTypeId == null) {
            throw new RuntimeException("未获取到默认任务类型ID");
        }
        return defaultJobTypeId;
    }


}
