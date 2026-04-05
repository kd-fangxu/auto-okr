package cn.iocoder.yudao.module.custom.thirdparty.a8.enums;


import java.util.HashMap;
import java.util.Map;

/**
 * @author ZuoBro
 * @date 2025/3/20
 */
public enum A8ErrorCode {
    A8_NEED_CONFIRM_ERROR("3003", "需要确认"),
    A8_UNKNOWN_ERROR("0000", "未知错误"),
    ;

    /**
     * 错误码
     */
    private String code;
    /**
     * 错误信息
     */
    private String message;
    private static Map<String, A8ErrorCode> errorCodeMap = new HashMap<>();

    static {
        for (A8ErrorCode value : values()) {
            errorCodeMap.put(value.getCode(), value);
        }
    }

    A8ErrorCode(String code, String message) {
        this.code = code;
        this.message = message;
    }

    public String getCode() {
        return code;
    }

    public void setCode(String code) {
        this.code = code;
    }

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public static A8ErrorCode codeOf(String code) {
        return errorCodeMap.get(code);
    }

    public static A8ErrorCode codeOfOrUnknown(String code) {
        final A8ErrorCode a8ErrorCode = errorCodeMap.get(code);
        return a8ErrorCode == null ? A8ErrorCode.A8_UNKNOWN_ERROR : a8ErrorCode;
    }

}
