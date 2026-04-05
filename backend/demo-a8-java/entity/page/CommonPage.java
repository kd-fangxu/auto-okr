package cn.iocoder.yudao.module.custom.thirdparty.a8.entity.page;


import java.io.Serializable;
import java.util.List;

/**
 * @author ZuoBro
 * @date 2025/5/26
 */
public class CommonPage<T> implements Serializable {
    private int page;
    private int pages;
    private int total;
    private int size;
    private boolean showTotal;
    private List<T> data;

    public int getPage() {
        return page;
    }

    public void setPage(int page) {
        this.page = page;
    }

    public int getPages() {
        return pages;
    }

    public void setPages(int pages) {
        this.pages = pages;
    }

    public int getTotal() {
        return total;
    }

    public void setTotal(int total) {
        this.total = total;
    }

    public int getSize() {
        return size;
    }

    public void setSize(int size) {
        this.size = size;
    }

    public boolean isShowTotal() {
        return showTotal;
    }

    public void setShowTotal(boolean showTotal) {
        this.showTotal = showTotal;
    }

    public List<T> getData() {
        return data;
    }

    public void setData(List<T> data) {
        this.data = data;
    }
}
