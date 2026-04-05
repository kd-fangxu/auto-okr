package cn.iocoder.yudao.module.custom.thirdparty.a8.entity;


/**
 * @author ZuoBro
 * @date 2025/5/26
 */
public class UserOnlineInfo {
    public static final UserOnlineInfo OFFLINE = new UserOnlineInfo(false, null, null);
    private boolean isOnline;

    private String userId;

    private String userName;

    public UserOnlineInfo(boolean isOnline, String userId, String userName) {
        this.isOnline = isOnline;
        this.userId = userId;
        this.userName = userName;
    }

    public boolean isOnline() {
        return isOnline;
    }

    public void setOnline(boolean online) {
        isOnline = online;
    }

    public String getUserId() {
        return userId;
    }

    public void setUserId(String userId) {
        this.userId = userId;
    }

    public String getUserName() {
        return userName;
    }

    public void setUserName(String userName) {
        this.userName = userName;
    }
}
