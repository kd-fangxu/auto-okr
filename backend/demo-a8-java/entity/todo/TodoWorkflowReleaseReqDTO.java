package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.todo;


import java.io.Serializable;

/**
 * @author ZuoBro
 * @date 2025/5/26
 */
public class TodoWorkflowReleaseReqDTO implements Serializable {
    private String action;
    private String processId;
    private String userId;

    public String getAction() {
        return action;
    }

    public void setAction(String action) {
        this.action = action;
    }

    public String getProcessId() {
        return processId;
    }

    public void setProcessId(String processId) {
        this.processId = processId;
    }

    public String getUserId() {
        return userId;
    }

    public void setUserId(String userId) {
        this.userId = userId;
    }
}
