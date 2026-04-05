package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.todo;


import java.io.Serializable;

/**
 * @author ZuoBro
 * @date 2025/5/26
 */
public class TodoWorkflowBatchAllReqDTO implements Serializable {
    private String affairId;
    private String attitude;
    private String category;
    private String conditionsOfNodes;
    private String content;
    private String defaultAttitude;
    private String parameter;
    private String subject;
    private String summaryId;

    public String getAffairId() {
        return affairId;
    }

    public void setAffairId(String affairId) {
        this.affairId = affairId;
    }

    public String getAttitude() {
        return attitude;
    }

    public void setAttitude(String attitude) {
        this.attitude = attitude;
    }

    public String getCategory() {
        return category;
    }

    public void setCategory(String category) {
        this.category = category;
    }

    public String getConditionsOfNodes() {
        return conditionsOfNodes;
    }

    public void setConditionsOfNodes(String conditionsOfNodes) {
        this.conditionsOfNodes = conditionsOfNodes;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public String getDefaultAttitude() {
        return defaultAttitude;
    }

    public void setDefaultAttitude(String defaultAttitude) {
        this.defaultAttitude = defaultAttitude;
    }

    public String getParameter() {
        return parameter;
    }

    public void setParameter(String parameter) {
        this.parameter = parameter;
    }

    public String getSubject() {
        return subject;
    }

    public void setSubject(String subject) {
        this.subject = subject;
    }

    public String getSummaryId() {
        return summaryId;
    }

    public void setSummaryId(String summaryId) {
        this.summaryId = summaryId;
    }
}
