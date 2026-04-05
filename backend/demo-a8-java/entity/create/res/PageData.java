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
public class PageData {

    private String pageCount;
    private String totalSize;
    private String pageSize;
    private String page;
    private List<PageDataItems> items;
    public void setPageCount(String pageCount) {
         this.pageCount = pageCount;
     }
     public String getPageCount() {
         return pageCount;
     }

    public void setTotalSize(String totalSize) {
         this.totalSize = totalSize;
     }
     public String getTotalSize() {
         return totalSize;
     }

    public void setPageSize(String pageSize) {
         this.pageSize = pageSize;
     }
     public String getPageSize() {
         return pageSize;
     }

    public void setPage(String page) {
         this.page = page;
     }
     public String getPage() {
         return page;
     }

    public List<PageDataItems> getItems() {
        return items;
    }

    public void setItems(List<PageDataItems> items) {
        this.items = items;
    }
}