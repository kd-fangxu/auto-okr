package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.collaboration;


import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;

/**
 * @author ZuoBro
 * @date 2024/11/8
 */
public class CollaborationInfo {
    // 工时模板id，默认是系统空白模板
    private String summaryId;

    private String formRecordId;

    private String formAppId;

    private String bodyType;

    private JSONObject workflowDefinition;

    private JSONArray assDocDomain;

    // attFileDomain
    private JSONArray attFileDomain;

    private JSONObject colMainData;

    private JSONObject comment_deal;

    public String getSummaryId() {
        return summaryId;
    }

    public void setSummaryId(String summaryId) {
        this.summaryId = summaryId;
    }

    public String getFormRecordId() {
        return formRecordId;
    }

    public void setFormRecordId(String formRecordId) {
        this.formRecordId = formRecordId;
    }

    public String getFormAppId() {
        return formAppId;
    }

    public void setFormAppId(String formAppId) {
        this.formAppId = formAppId;
    }

    public String getBodyType() {
        return bodyType;
    }

    public void setBodyType(String bodyType) {
        this.bodyType = bodyType;
    }

    public JSONObject getWorkflowDefinition() {
        return workflowDefinition;
    }

    public void setWorkflowDefinition(JSONObject workflowDefinition) {
        this.workflowDefinition = workflowDefinition;
    }

    public JSONArray getAssDocDomain() {
        return assDocDomain;
    }

    public void setAssDocDomain(JSONArray assDocDomain) {
        this.assDocDomain = assDocDomain;
    }

    public JSONArray getAttFileDomain() {
        return attFileDomain;
    }

    public void setAttFileDomain(JSONArray attFileDomain) {
        this.attFileDomain = attFileDomain;
    }

    public JSONObject getColMainData() {
        return colMainData;
    }

    public void setColMainData(JSONObject colMainData) {
        this.colMainData = colMainData;
    }

    public JSONObject getComment_deal() {
        return comment_deal;
    }

    public void setComment_deal(JSONObject comment_deal) {
        this.comment_deal = comment_deal;
    }
}
