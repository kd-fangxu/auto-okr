package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.calculate;


import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.save.A8WorkFormSaveEntity;

import java.util.List;

/**
 * @author ZuoBro
 * @date 2024/11/11
 */
public class CalculateChangeInfo {
    private List<String> changeFields;
    private String fieldName;
    private String formId;
    private String formRecordId;
    private String formMasterDataId;
    private String formSonTableName;
    private String rightId;
    private A8WorkFormSaveEntity mergeData;

    public List<String> getChangeFields() {
        return changeFields;
    }

    public void setChangeFields(List<String> changeFields) {
        this.changeFields = changeFields;
    }

    public String getFieldName() {
        return fieldName;
    }

    public void setFieldName(String fieldName) {
        this.fieldName = fieldName;
    }

    public String getFormId() {
        return formId;
    }

    public void setFormId(String formId) {
        this.formId = formId;
    }

    public String getFormRecordId() {
        return formRecordId;
    }

    public void setFormRecordId(String formRecordId) {
        this.formRecordId = formRecordId;
    }

    public String getFormMasterDataId() {
        return formMasterDataId;
    }

    public void setFormMasterDataId(String formMasterDataId) {
        this.formMasterDataId = formMasterDataId;
    }

    public String getFormSonTableName() {
        return formSonTableName;
    }

    public void setFormSonTableName(String formSonTableName) {
        this.formSonTableName = formSonTableName;
    }

    public String getRightId() {
        return rightId;
    }

    public void setRightId(String rightId) {
        this.rightId = rightId;
    }

    public A8WorkFormSaveEntity getMergeData() {
        return mergeData;
    }

    public void setMergeData(A8WorkFormSaveEntity mergeData) {
        this.mergeData = mergeData;
    }
}
