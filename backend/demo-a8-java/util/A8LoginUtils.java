package cn.iocoder.yudao.module.custom.thirdparty.a8.util;


import cn.hutool.core.codec.Base64;
import cn.hutool.core.net.URLEncodeUtil;
import cn.hutool.crypto.SecureUtil;
import cn.iocoder.yudao.module.custom.thirdparty.a8.constant.A8Constant;
import cn.iocoder.yudao.module.custom.thirdparty.a8.entity.UserOnlineInfo;
import com.eclipsesource.v8.V8;
import com.eclipsesource.v8.V8Array;
import okhttp3.Headers;
import org.apache.commons.collections4.CollectionUtils;
import org.apache.commons.io.IOUtils;
import org.apache.commons.lang3.StringUtils;
import org.apache.commons.lang3.tuple.Pair;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.cache.Cache;
import org.springframework.cache.CacheManager;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.Resource;
import org.springframework.core.io.support.PathMatchingResourcePatternResolver;
import org.springframework.http.*;
import org.springframework.web.client.RestTemplate;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * @author ZuoBro
 * @date 2024/11/27
 */
@Configuration(proxyBeanMethods = false)
public class A8LoginUtils {
    private static final Logger LOGGER = LoggerFactory.getLogger(A8LoginUtils.class);
    private static final Pattern USER_ONLINE_INFO_PATTERN = Pattern.compile("^\\{I:'([^']+)',K:'([^']+)'");
    private static String a8Url = "http://120.35.0.67:28101";
    private static final RestTemplateWrapper REST_TEMPLATE_WRAPPER = new RestTemplateWrapper(new RestTemplate());
    /**
     * 随机用户缓存AES密钥
     */
    private static final String RANDOM_COOKIE_CACHE_AES_KEY = StringUtils.leftPad(String.valueOf(new SecureRandom().nextLong()), 32, "0");
    private static CacheManager cacheManager;
    private static final String CRYPTO_JS;
    private static final ThreadLocal<V8> V8_THREAD_LOCAL;


    static {
        try {
            // /seeyon/common/js/crypto.js?V=V8_1SP2_230116_1705096
            // ?V=V8_1SP2_230116_1705096 可以从main.do中的resSuffix获取
            final Resource resource = new PathMatchingResourcePatternResolver().getResource("classpath:CryptoJs.js");
            CRYPTO_JS = IOUtils.toString(resource.getURI(), StandardCharsets.UTF_8);
        } catch (IOException e) {
            LOGGER.error("初始化CryptoJs时错误。", e);
            throw new RuntimeException(e);
        }
        V8_THREAD_LOCAL = ThreadLocal.withInitial(() -> {
            final V8 v8Runtime = V8.createV8Runtime();
            v8Runtime.executeVoidScript(CRYPTO_JS);
            v8Runtime.executeVoidScript("function encryptPassword(oPwd, _SecuritySeed) {return CryptoJS.DES.encrypt(CryptoJS.enc.Utf8.parse(oPwd), _SecuritySeed).toString();}");
            return v8Runtime;
        });
    }

    public A8LoginUtils(CacheManager cacheManager) {
        A8LoginUtils.cacheManager = cacheManager;
    }

    public static void setA8Url(String a8Url) {
        A8LoginUtils.a8Url = a8Url;
    }
    public static boolean isLogin(String cookie) {
        return getUserOnlineInfo(cookie).isOnline();
    }

    public static UserOnlineInfo getUserOnlineInfo(String cookie) {
        final String checkResult = getLoginCheckResult(cookie);
        if (checkResult.startsWith("[") || StringUtils.isEmpty(checkResult)) {
            LOGGER.debug("Cookie已失效[{}]，原因：{}", cookie, StringUtils.isEmpty(checkResult) ? "帐号在另一地点登录，被迫下线" : checkResult);
            return UserOnlineInfo.OFFLINE;
        }
        final Matcher matcher = USER_ONLINE_INFO_PATTERN.matcher(checkResult);
        if (!matcher.find()) {
            LOGGER.debug("Cookie已失效[{}]，原因：解析用户在线信息失败，响应信息：{}", cookie, checkResult);
            throw new RuntimeException("解析用户在线信息失败");
        }
        return new UserOnlineInfo(true, matcher.group(1), matcher.group(2));
    }

    private static String getLoginCheckResult(String cookie) {
        return REST_TEMPLATE_WRAPPER.getForString(a8Url + "/seeyon/getAJAXOnlineServlet?V=0." + generateRandomId(17), cookie);
    }

    public static String login(String userName, String password) {
        // 登录获取的cookie提示被迫下线的话请将浏览器会话登出
        final Pair<String, String> securitySeedAndCookie = getSecuritySeed();
        final String securitySeed = securitySeedAndCookie.getLeft();
        final String cookie = securitySeedAndCookie.getRight();
        final String encryptPwd = encryptPwd(password, securitySeed);
        final RestTemplate restTemplate = REST_TEMPLATE_WRAPPER.getRestTemplate();
        final RequestEntity<String> requestEntity = RequestEntity.post(a8Url + "/seeyon/main.do?method=login")
                .contentType(MediaType.APPLICATION_FORM_URLENCODED)
                .header(HttpHeaders.COOKIE, cookie)
                .header(HttpHeaders.REFERER, a8Url + "/seeyon/main.do")
                .header(HttpHeaders.USER_AGENT, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
                // 重要：参数必须使用urlEncode编码，加密的密码存在+字符，不处理会出现偶尔成功（登录成功时加密密码无+字符）
                .body(urlEncodeFormData(String.format("authorization=&login.timezone=GMT+8:00&province=&city=&redirect_url=&token_login_app_id=&token_login_third_user_id=&request_auth_authenticator=&rectangle=&login_username=%s&trustdo_type=&login_password=%s&login_validatePwdStrength=3&selGroup=&phone_number=&trustdo_type=&login_smsVerifyCode=&trustdo_type=&random=&fontSize=12&screenWidth=1920&screenHeight=1080", userName, encryptPwd)));

        final ResponseEntity<String> responseEntity = restTemplate.exchange(requestEntity, String.class);
        if (!responseEntity.getStatusCode().is2xxSuccessful() && !responseEntity.getStatusCode().is3xxRedirection()) {
            throw new RuntimeException("登录失败[" + userName + "], 状态码：" + responseEntity.getStatusCode());
        }
        try {
            final String cookieFromResponse = getCookieFromResponse(responseEntity.getHeaders());
            if ("ok".equals(responseEntity.getHeaders().getFirst("loginok"))) {
                return cookieFromResponse;
            } else {
                throw new RuntimeException("登录失败[" + userName + "], 获取的cookie无效：" + cookieFromResponse);
            }
        } catch (Exception e) {
            LOGGER.error("登录失败[{}], 获取cookie信息异常", userName, e);
            throw new RuntimeException("登录失败[" + userName + "], 获取cookie信息异常：" + e.getMessage());
        }
    }

    public static String loginWithCache(String userName, String password) {
        // 从缓存获取用户关联a8账户上次的cookie并检查是否有效，有效则无需再次登录（此处会将用户正在进行的会话踢掉）
        final String userCookieCache = getUserCookieCache(userName);
        if (StringUtils.isNotEmpty(userCookieCache)) {
            // 检查是否可用
            if (isLogin(userCookieCache)) {
                return userCookieCache;
            }
        }
        // 登录
        final String result = login(userName, password);
        // 缓存
        try {
            setUserCookieCache(userName, result);
        } catch (Exception e) {
            LOGGER.warn("缓存cookie异常, userName={}, cookie={}", userName, result, e);
        }
        return result;
    }


    private static Pair<String, String> getSecuritySeed() {
        final RestTemplate restTemplate = REST_TEMPLATE_WRAPPER.getRestTemplate();
        ResponseEntity<String> responseEntity = null;
        final RequestEntity.HeadersBuilder<?> headersBuilder = RequestEntity.get(a8Url + "/seeyon/main.do");
        final RequestEntity<Void> requestEntity = headersBuilder
                .header(HttpHeaders.USER_AGENT, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
                .build();
        responseEntity = restTemplate.exchange(requestEntity, String.class);
        String cookie = getCookieFromResponse(responseEntity.getHeaders());
        String result = responseEntity.getBody();
        if (StringUtils.isEmpty(result)) {
            throw new RuntimeException("获取安全种子失败, 响应内容为空");
        }
        final Pattern pattern = Pattern.compile("_SecuritySeed\\s*=\\s*'([0-9-]+)'");
        final Matcher matcher = pattern.matcher(result);
        if (matcher.find()) {
            LOGGER.debug("Login SecuritySeed: {}", matcher.group(1));
            LOGGER.debug("Login Cookie: {}", cookie);
            // 登录时需要使用获取种子时cookie登录，否则校验不通过
            return Pair.of(matcher.group(1), cookie);
        } else {
            throw new RuntimeException("未找到安全种子");
        }
    }

    private static String getCookieFromResponse(HttpHeaders headers) {
        if (headers == null) {
            return "";
        }
        final List<String> setCookies = headers.get(HttpHeaders.SET_COOKIE);
        if (setCookies == null) {
            return "";
        }
        StringBuilder cookie = new StringBuilder();
        for (String setCookie : setCookies) {
            cookie.append(setCookie.split(";")[0])
                    .append("; ");
        }
        return cookie.toString();
    }

    private static String getCookieFromResponse(Headers headers) {
        if (headers == null) {
            return "";
        }
        final List<String> setCookies = headers.values(HttpHeaders.SET_COOKIE);
        if (CollectionUtils.isEmpty(setCookies)) {
            return "";
        }
        StringBuilder cookie = new StringBuilder();
        for (String setCookie : setCookies) {
            cookie.append(setCookie.split(";")[0])
                    .append("; ");
        }
        return cookie.toString();
    }

    private static String encryptPwd(String password, String securitySeed) {
        V8 a8PasswordEncryptV8Runtime = V8_THREAD_LOCAL.get();
//        final V8 a8PasswordEncryptV8Runtime = V8.createV8Runtime();
//        a8PasswordEncryptV8Runtime.executeVoidScript(CRYPTO_JS);
//        a8PasswordEncryptV8Runtime.executeVoidScript("function encryptPassword(oPwd, _SecuritySeed) {return CryptoJS.DES.encrypt(CryptoJS.enc.Utf8.parse(oPwd), _SecuritySeed).toString();}");
        final V8Array array = new V8Array(a8PasswordEncryptV8Runtime);
        array.push(password);
        array.push(securitySeed);
        final String encryptPassword = a8PasswordEncryptV8Runtime.executeStringFunction("encryptPassword", array);
//        a8PasswordEncryptV8Runtime.release(false);
        return encryptPassword;
    }

    private static String generateRandomId(int length) {
        final long randomId = new SecureRandom().nextLong();
        return (StringUtils.leftPad((Math.abs(randomId) + ""), length, "0").substring(0, length));
    }

    private static String urlEncodeFormData(String formDataStr) {
        StringBuilder result = new StringBuilder();
        for (String pair : formDataStr.split("&")) {
            final String[] kv = pair.split("=", 2);
            if (kv.length == 2) {
                result.append(kv[0]).append("=").append(URLEncodeUtil.encodeAll(kv[1]));
            } else {
                result.append(kv[0]).append("=");
            }
            result.append("&");
        }
        return StringUtils.stripEnd(result.toString(), "&");
    }

    private static String getUserCookieCache(String userName) {
        final Cache cache = cacheManager.getCache(A8Constant.A8_USER_COOKIE_CACHE_NAME);
        if (cache == null) {
            throw new IllegalArgumentException("获取缓存异常[null]");
        }
        final String encrypted = cache.get(userName, String.class);
        if (StringUtils.isEmpty(encrypted)) {
            return null;
        }
        try {
            final byte[] decode = Base64.decode(encrypted.getBytes(StandardCharsets.UTF_8));
            return new String(SecureUtil.aes(RANDOM_COOKIE_CACHE_AES_KEY.getBytes(StandardCharsets.UTF_8)).decrypt(decode));
        } catch (Exception e) {
            LOGGER.error("[getUserCookieCache] 解密失败，userName: {}, encrypted: {}", userName, encrypted, e);
            return null;
        }
    }

    private static void setUserCookieCache(String userName, String cookie) {
        final Cache cache = cacheManager.getCache(A8Constant.A8_USER_COOKIE_CACHE_NAME);
        if (cache == null) {
            throw new IllegalArgumentException("获取缓存异常[null]");
        }
        if (StringUtils.isEmpty(cookie)) {
            cache.evictIfPresent(userName);
            return;
        }
        final byte[] encrypted = SecureUtil.aes(RANDOM_COOKIE_CACHE_AES_KEY.getBytes(StandardCharsets.UTF_8)).encrypt(cookie.getBytes(StandardCharsets.UTF_8));
        final String encode = Base64.encode(encrypted);
        cache.put(userName, encode);
    }

}
