package cn.iocoder.yudao.module.custom.thirdparty.a8.util;


import com.alibaba.fastjson.JSON;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.RequestEntity;
import org.springframework.http.ResponseEntity;
import org.springframework.web.client.RestTemplate;

/**
 * @author ZuoBro
 * @date 2024/11/27
 */
public class RestTemplateWrapper {
    private RestTemplate restTemplate;

    public RestTemplateWrapper(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    public RestTemplate getRestTemplate() {
        return restTemplate;
    }

    public String getForString(String url) {
        return getForString(url, "");
    }

    public String getForString(String url, String cookie) {
        return getForStringEntity(url, cookie).getBody();
    }

    public ResponseEntity<String> getForStringEntity(String url, String cookie) {
        final RequestEntity<Void> requestEntity = RequestEntity.get(url)
                .header(HttpHeaders.COOKIE, cookie)
                .build();
        final ResponseEntity<String> responseEntity = restTemplate.exchange(requestEntity, String.class);
        if (!responseEntity.getStatusCode().is2xxSuccessful()) {
            throw new RuntimeException("请求失败, 状态码：" + responseEntity.getStatusCode().value());
        }
        return responseEntity;
    }

    public String postForString(String url, String cookie, Object ob) {
        return postForString(url, cookie, "", ob);
    }

    public String postForString(String url, String cookie, String referer, Object ob, MediaType mediaType) {
        return postForString(url, cookie, referer, ob, mediaType, false);
    }

    public String postForString(String url, String cookie, String referer, Object ob, MediaType mediaType, boolean isUrlFormData) {
        final RequestEntity<String> requestEntity = RequestEntity.post(url)
                .contentType(mediaType)
                .header(HttpHeaders.COOKIE, cookie)
                .header(HttpHeaders.REFERER, referer)
                .body(!isUrlFormData ? JSON.toJSONString(ob) : ((String) ob));
        final ResponseEntity<String> responseEntity = restTemplate.exchange(requestEntity, String.class);
        if (!responseEntity.getStatusCode().is2xxSuccessful()) {
            throw new RuntimeException("请求失败, 状态码：" + responseEntity.getStatusCode().value());
        }
        return responseEntity.getBody();
    }

    public String postForString(String url, String cookie, String referer, Object ob) {
        return postForString(url, cookie, referer, ob, MediaType.APPLICATION_JSON);
    }

    public String postFormDataForString(String url, String cookie, String referer, String formData) {
        return postForString(url, cookie, referer, formData, MediaType.APPLICATION_FORM_URLENCODED, false);
    }

    public String postUrlFormDataForString(String url, String cookie, String referer, String urlFormData) {
        return postForString(url, cookie, referer, urlFormData, MediaType.APPLICATION_FORM_URLENCODED, true);
    }
}
