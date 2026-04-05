package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.config;


/**
 * @author ZuoBro
 * @date 2024/11/28
 */
public class A8UserConfig {
    private String userName;

    private String password;

    private String templateId;

    private String templateName;

    /**
     * 参与任务名称
     */
    private String jobName;

    public String getUserName() {
        return userName;
    }

    public void setUserName(String userName) {
        this.userName = userName;
    }

    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    public String getTemplateId() {
        return templateId;
    }

    public void setTemplateId(String templateId) {
        this.templateId = templateId;
    }

    public String getTemplateName() {
        return templateName;
    }

    public void setTemplateName(String templateName) {
        this.templateName = templateName;
    }
}
