/**
  * Copyright 2024 bejson.com
  */
package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.create.res;

/**
 * Auto-generated: 2024-11-08 16:48:47
 *
 * @author bejson.com (i@bejson.com)
 * @website http://www.bejson.com/java2pojo/
 */
public class Data {

    private String code;
    private DataDetail data;
    private int success;
    private String message;
    public void setCode(String code) {
         this.code = code;
     }
     public String getCode() {
         return code;
     }

    public DataDetail getData() {
        return data;
    }

    public void setData(DataDetail data) {
        this.data = data;
    }

    public void setSuccess(int success) {
         this.success = success;
     }
     public int getSuccess() {
         return success;
     }

    public void setMessage(String message) {
         this.message = message;
     }
     public String getMessage() {
         return message;
     }

}