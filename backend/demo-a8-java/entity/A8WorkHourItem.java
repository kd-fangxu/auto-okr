package cn.iocoder.yudao.module.custom.thirdparty.a8.entity;


import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * @author ZuoBro
 * @date 2025/2/25
 */
public class A8WorkHourItem {
    private LocalDateTime activityDate;
    private String jobTypeId;
    private BigDecimal costTime;
    private String description;

    public A8WorkHourItem() {

    }

    public LocalDateTime getActivityDate() {
        return activityDate;
    }

    public void setActivityDate(LocalDateTime activityDate) {
        this.activityDate = activityDate;
    }

    public String getJobTypeId() {
        return jobTypeId;
    }

    public void setJobTypeId(String jobTypeId) {
        this.jobTypeId = jobTypeId;
    }

    public BigDecimal getCostTime() {
        return costTime;
    }

    public void setCostTime(BigDecimal costTime) {
        this.costTime = costTime;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }
}
