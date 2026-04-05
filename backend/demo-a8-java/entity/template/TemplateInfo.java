package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.template;


import java.io.Serializable;

/**
 * @author ZuoBro
 * @date 2024/12/2
 */
public class TemplateInfo implements Serializable {
    private String bodyType;
    private boolean cap4;
    private String categoryIds;
    private int categoryType;
    private String formAppId;
    private String formParentid;
    private String fullName;
    private String iconSkin;
    private String id;
    private String isInfo;
    private String name;
    private String pId;
    private boolean system;
    private String type;
    private String workflowId;

    public String getBodyType() {
        return bodyType;
    }

    public void setBodyType(String bodyType) {
        this.bodyType = bodyType;
    }

    public boolean isCap4() {
        return cap4;
    }

    public void setCap4(boolean cap4) {
        this.cap4 = cap4;
    }

    public String getCategoryIds() {
        return categoryIds;
    }

    public void setCategoryIds(String categoryIds) {
        this.categoryIds = categoryIds;
    }

    public int getCategoryType() {
        return categoryType;
    }

    public void setCategoryType(int categoryType) {
        this.categoryType = categoryType;
    }

    public String getFormAppId() {
        return formAppId;
    }

    public void setFormAppId(String formAppId) {
        this.formAppId = formAppId;
    }

    public String getFormParentid() {
        return formParentid;
    }

    public void setFormParentid(String formParentid) {
        this.formParentid = formParentid;
    }

    public String getFullName() {
        return fullName;
    }

    public void setFullName(String fullName) {
        this.fullName = fullName;
    }

    public String getIconSkin() {
        return iconSkin;
    }

    public void setIconSkin(String iconSkin) {
        this.iconSkin = iconSkin;
    }

    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public String getIsInfo() {
        return isInfo;
    }

    public void setIsInfo(String isInfo) {
        this.isInfo = isInfo;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getpId() {
        return pId;
    }

    public void setpId(String pId) {
        this.pId = pId;
    }

    public boolean isSystem() {
        return system;
    }

    public void setSystem(boolean system) {
        this.system = system;
    }

    public String getType() {
        return type;
    }

    public void setType(String type) {
        this.type = type;
    }

    public String getWorkflowId() {
        return workflowId;
    }

    public void setWorkflowId(String workflowId) {
        this.workflowId = workflowId;
    }
}
