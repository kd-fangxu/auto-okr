package cn.iocoder.yudao.module.custom.thirdparty.a8.util;


import org.apache.commons.lang3.StringUtils;

import java.security.SecureRandom;

/**
 * @author ZuoBro
 * @date 2025/5/26
 */
public class RandomUtils {
    public static String generateRandomId(int length) {
        final long randomId = new SecureRandom().nextLong();
        return (StringUtils.leftPad((Math.abs(randomId) + ""), length, "0").substring(0, length));
    }

}
