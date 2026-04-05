/**
  * Copyright 2024 bejson.com
  */
package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.res;
import java.util.List;

/**
 * Auto-generated: 2024-11-08 16:48:47
 *
 * @author bejson.com (i@bejson.com)
 * @website http://www.bejson.com/java2pojo/
 */
public class AttachmentInfo {

    private BaseAttachmentInfo baseAttachmentInfo;
    private List<String> attachmentInfos;
    public void setBaseAttachmentInfo(BaseAttachmentInfo baseAttachmentInfo) {
         this.baseAttachmentInfo = baseAttachmentInfo;
     }
     public BaseAttachmentInfo getBaseAttachmentInfo() {
         return baseAttachmentInfo;
     }

    public void setAttachmentInfos(List<String> attachmentInfos) {
         this.attachmentInfos = attachmentInfos;
     }
     public List<String> getAttachmentInfos() {
         return attachmentInfos;
     }

}