package cn.iocoder.yudao.module.custom.thirdparty.a8.exception;


import cn.iocoder.yudao.module.custom.thirdparty.a8.enums.A8ErrorCode;

/**
 * @author ZuoBro
 * @date 2025/3/20
 */
public class A8Exception extends RuntimeException {
    private A8ErrorCode errorCode;
    private String errorMessage;

    public A8Exception(A8ErrorCode errorCode) {
        super(errorCode.getMessage());
        this.errorCode = errorCode;
        this.errorMessage = errorCode.getMessage();
    }

    public A8Exception(A8ErrorCode errorCode, String errorMessage) {
        super(errorMessage);
        this.errorCode = errorCode;
        this.errorMessage = errorMessage;
    }

    public A8ErrorCode getErrorCode() {
        return errorCode;
    }

    public String getErrorMessage() {
        return errorMessage;
    }
}
