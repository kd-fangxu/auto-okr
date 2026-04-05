package cn.iocoder.yudao.module.custom.thirdparty.a8.util;


import cn.hutool.core.net.URLEncodeUtil;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.UserOnlineInfo;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.page.CommonPage;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.todo.Todo;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.todo.TodoWorkflowBatchAllReqDTO;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.todo.TodoWorkflowReleaseReqDTO;
import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;
import org.apache.commons.lang3.StringUtils;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestTemplate;

import java.util.*;
import java.util.stream.Collectors;

/**
 * @author ZuoBro
 * @date 2025/5/26
 */
@Configuration(proxyBeanMethods = false)
public class A8TodoUtils {
    private static final Logger LOGGER = LoggerFactory.getLogger(A8TodoUtils.class);
    private static final int MAX_PAGE = 20;
    private static final int PER_PAGE_SIZE = 500;

    private static final String TODO_WORK_HOUR_CHECK_NODE_NAME = "工时检查";
    private static final String TODO_WORK_HOUR_INFORM_NODE_NAME = "知会";
    // 默认的工时检查工作流批准确认动作 14，固定
    private static final String DEFAULT_WORK_HOUR_CHECK_WORKFLOW_APPROVAL_ACTION = "14";

    private static String a8Url = "http://120.35.0.67:28101";
    private static final RestTemplateWrapper REST_TEMPLATE_WRAPPER = new RestTemplateWrapper(new RestTemplate());


    public static void setA8Url(String a8Url) {
        A8TodoUtils.a8Url = a8Url;
    }

    /**
     * 获取用户当前处于工时检查节点的待办事项
     * @param cookie
     * @return
     */
    public static List<Todo> getUserWorkHourTodoList(String cookie) {
        List<Todo> todoList = new ArrayList<>();
        int page = 1;
        while (page <= MAX_PAGE) {
            final CommonPage<Todo> userTodoPageList = getUserTodoList(page, cookie);
            todoList.addAll(userTodoPageList.getData());
            if (userTodoPageList.getPages() < page + 1) {
                break;
            }
            page ++;
        }
        // 过滤掉非工时检查和知会节点的待办事项
        return todoList.stream()
                .filter(todo -> TODO_WORK_HOUR_CHECK_NODE_NAME.equals(todo.getNodeName()) || TODO_WORK_HOUR_INFORM_NODE_NAME.equals(todo.getNodeName()))
                .collect(Collectors.toList());
    }

    /**
     * 获取当前用户待办事项
     * @param page
     * @param cookie
     * @return
     */
    private static CommonPage<Todo> getUserTodoList(int page, String cookie) {
        String url = a8Url + "/seeyon/ajax.do?method=ajaxAction&managerName=colManager";
        String formData = "managerMethod=getPendingList&arguments=" + URLEncodeUtil.encode( "[{\"page\":"+ page +",\"size\":" + PER_PAGE_SIZE + "},{}]");
        final String res;
        try {
            res = REST_TEMPLATE_WRAPPER.postUrlFormDataForString(url, cookie, null, formData);
        } catch (HttpClientErrorException e) {
            LOGGER.error("获取用户待办事项列表失败，异常信息：", e);
            throw new RuntimeException("获取用户待办事项列表失败，请求异常，响应结果：" + e.getStatusCode());
        }
        final CommonPage commonPage = JSON.parseObject(res, CommonPage.class);
        LOGGER.debug("获取用户待办事项列表原始响应信息：{}", res);
        if (commonPage.getData() == null) {
            LOGGER.error("获取用户待办事项列表失败，未获取到列表信息，响应信息：{}", res);
            throw new RuntimeException("获取用户待办事项列表失败，未获取到列表信息");
        }
        List<Todo> todoList = new ArrayList<>(commonPage.getData().size());
        for (Object todo : commonPage.getData()) {
            final Todo todoObj = JSON.parseObject(todo.toString(), Todo.class);
            todoList.add(todoObj);
        }
        commonPage.setData(todoList);
        return commonPage;
    }


    public static void batchApproval(List<Todo> todoList, String cookie) {
        final UserOnlineInfo userOnlineInfo = A8LoginUtils.getUserOnlineInfo(cookie);
        if (!userOnlineInfo.isOnline()) {
            LOGGER.error("批量审核待办事项失败，用户已下线， cookie={}", cookie);
            throw new RuntimeException("批量通过待办事项失败，用户已下线");
        }
        // 同意流程
        batchAllForAgree(todoList, cookie);
        // 批量通过
        String url = a8Url + "/seeyon/rest/workflow/batchReleaseWorkflow";
        List<TodoWorkflowReleaseReqDTO> dtoList = new ArrayList<>();
        for (Todo todo : todoList) {
            final TodoWorkflowReleaseReqDTO reqDTO = new TodoWorkflowReleaseReqDTO();
            reqDTO.setUserId(userOnlineInfo.getUserId());
            reqDTO.setProcessId(todo.getProcessId());
            reqDTO.setAction(DEFAULT_WORK_HOUR_CHECK_WORKFLOW_APPROVAL_ACTION);
            dtoList.add(reqDTO);
        }
        final String json = JSON.toJSONString(dtoList);
        LOGGER.debug("[user/{}-{}]批量审核待办事项请求参数：{}", userOnlineInfo.getUserId(), userOnlineInfo.getUserName(), json);
        final String res;
        try {
            res = REST_TEMPLATE_WRAPPER.postForString(url, cookie, null, dtoList);
        } catch (HttpClientErrorException e) {
            LOGGER.error("[user/{}-{}]批量审核待办事项提交失败，异常信息：", userOnlineInfo.getUserId(), userOnlineInfo.getUserName(), e);
            throw new RuntimeException("批量审核待办事项提交失败，请求异常，响应结果：" + e.getStatusCode());
        }
        LOGGER.debug("[user/{}-{}]批量审核待办事项原始响应信息：{}", userOnlineInfo.getUserId(), userOnlineInfo.getUserName(), res);
        final JSONObject parsed = JSON.parseObject(res);
        if (!Objects.equals(parsed.getInteger("code"), 0)) {
            LOGGER.error("[user/{}-{}]批量审核待办事项提交失败", userOnlineInfo.getUserId(), userOnlineInfo.getUserName());
            throw new RuntimeException("批量审核待办事项提交失败，服务返回错误信息：" + StringUtils.trimToEmpty(parsed.getString("message")));
        }
        LOGGER.debug("[user/{}-{}]批量审核待办事项提交成功", userOnlineInfo.getUserId(), userOnlineInfo.getUserName());
    }

    private static void batchAllForAgree(List<Todo> todoList, String cookie) {
        final JSONArray arguments = new JSONArray();
        List<TodoWorkflowBatchAllReqDTO> reqDTOList = new ArrayList<>();
        arguments.add(reqDTOList);
        for (Todo todo : todoList) {
            final TodoWorkflowBatchAllReqDTO reqDTO = new TodoWorkflowBatchAllReqDTO();
            reqDTO.setAffairId(todo.getAffairId());
            reqDTO.setCategory("1");
            reqDTO.setConditionsOfNodes(null);
            reqDTO.setContent("");
            reqDTO.setDefaultAttitude("agree");
            reqDTO.setParameter("[]_0");
            reqDTO.setSubject(todo.getSubject());
            reqDTO.setSummaryId(todo.getSummaryId());
            if (TODO_WORK_HOUR_INFORM_NODE_NAME.equals(todo.getNodeName())) {
                reqDTO.setAttitude("defaultAttitude");
            }
            if (TODO_WORK_HOUR_CHECK_NODE_NAME.equals(todo.getNodeName())) {
                reqDTO.setAttitude("");
            }
            reqDTOList.add(reqDTO);
        }
        final String url = a8Url + "/seeyon/ajax.do?method=ajaxAction&managerName=batchManager";

        // 参数内容可能包含&字符，需要全编码
        String formData = "managerMethod=batchAll&arguments=" + URLEncodeUtil.encodeAll(arguments.toJSONString());
        LOGGER.debug("批量预审核待办事项请求参数：{}", formData);
        final String res;
        try {
            res = REST_TEMPLATE_WRAPPER.postUrlFormDataForString(url, cookie, null, formData);
        } catch (HttpClientErrorException e) {
            LOGGER.error("批量预审核待办事项失败，异常信息：", e);
            throw new RuntimeException("批量预审核待办事项失败，请求异常，响应结果：" + e.getStatusCode());
        }
        LOGGER.debug("批量预审核待办事项原始响应信息：{}", res);
        JSONArray parsed = JSON.parseArray(res);
        List<String> errorList = new ArrayList<>();
        int index = 1;
        for (Object o : parsed) {
            if (!Objects.equals("ok_success", o)) {
                errorList.add(String.format("%d.%s", index, o));
            }
        }
        if (!errorList.isEmpty()) {
            LOGGER.error("批量预审核待办事项失败，服务返回错误信息：{}", errorList);
            throw new RuntimeException("批量预审核待办事项失败，服务返回错误信息：" + errorList);
        }
    }

    public static void main(String[] args) throws Exception {
        String cookie = "ts=1748310175773; JSESSIONID=5657F25546A957D1CA357DE71F509351; login_locale=zh_CN; loginPageURL=;";
        System.out.println(A8LoginUtils.isLogin(cookie));
//        // 获取待办事项
        final List<Todo> todoList = getUserWorkHourTodoList(cookie);
//        System.out.println(todoList.size());
//        // 审核最后两条
//        batchApproval(Arrays.asList(todoList.get(todoList.size() - 2), todoList.get(todoList.size() - 1)), cookie);
//        batchApproval(todoList, cookie);
    }
}
