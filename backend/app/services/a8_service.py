"""
A8 工时系统 Python 客户端
将 A8Client.java 翻译为 Python 实现
"""

import json
import re
import time
import math
import uuid
import logging
from datetime import datetime, date, timedelta
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import urllib.parse

import requests
from bs4 import BeautifulSoup
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# A8 系统常量（默认值）
A8_URL = "http://120.35.0.67:28101"
A8_HOURS_OF_DAY = 8
DEFAULT_JOB_TYPE_NAME = "开发"
DEFAULT_A8_RIGHT_ID = "2347691809210188539.-1900397636481823472_2471550285259033538.8156955229971566454"
DEFAULT_SUBMIT_FLOW_OPTIONS = {
    "process_term_type": "0",
    "process_term_type_text": "自动终止",
    "important_level": "1",
    "important_level_text": "普通",
    "deadline_template": "2880",
    "deadline_template_text": "2天",
    "col_pigeonhole": "1",
    "col_pigeonhole_text": "无",
    "advance_remind": "0",
    "advance_remind_text": "无",
    "remind_interval": "2880",
}

# Cookie 缓存文件
COOKIE_CACHE_FILE = (
    Path(__file__).parent.parent.parent / "data" / "a8_cookie_cache.json"
)


class A8Config(BaseModel):
    url: str = A8_URL
    username: str = ""
    password: str = ""
    auto_approve: bool = False
    auto_ignore_push_warning: bool = False
    browser_cookie: str = ""  # 用户提供的浏览器cookie，用于绕过脚本登录限制
    right_id: str = DEFAULT_A8_RIGHT_ID
    process_term_type: str = DEFAULT_SUBMIT_FLOW_OPTIONS["process_term_type"]
    process_term_type_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["process_term_type_text"]
    important_level: str = DEFAULT_SUBMIT_FLOW_OPTIONS["important_level"]
    important_level_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["important_level_text"]
    deadline_template: str = DEFAULT_SUBMIT_FLOW_OPTIONS["deadline_template"]
    deadline_template_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["deadline_template_text"]
    col_pigeonhole: str = DEFAULT_SUBMIT_FLOW_OPTIONS["col_pigeonhole"]
    col_pigeonhole_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["col_pigeonhole_text"]
    advance_remind: str = DEFAULT_SUBMIT_FLOW_OPTIONS["advance_remind"]
    advance_remind_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["advance_remind_text"]
    remind_interval: str = DEFAULT_SUBMIT_FLOW_OPTIONS["remind_interval"]


# ============== A8LoginUtils - 登录工具类 ==============


class A8LoginUtils:
    """A8 登录工具类，支持 Cookie 缓存"""

    _cache: Dict[str, Any] = {}

    @classmethod
    def set_a8_url(cls, url: str):
        cls._cache["a8_url"] = url

    # 类变量：缓存 crypto.js 内容和 MiniRacer 上下文
    _crypto_js: Optional[str] = None
    _v8_context: Optional[Any] = None

    @classmethod
    def _fetch_crypto_js(cls, url: str) -> str:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        text = response.text or ""
        if "CryptoJS" not in text:
            raise Exception("crypto.js 内容异常，未找到 CryptoJS")
        return text

    @classmethod
    def _get_crypto_js(cls, force_refresh: bool = False) -> str:
        """获取 crypto.js 内容（类级别缓存）"""
        if not force_refresh and cls._crypto_js and "CryptoJS" in cls._crypto_js:
            return cls._crypto_js

        a8_url = cls._cache.get("a8_url", A8_URL).rstrip("/")
        crypto_urls = [
            f"{a8_url}/seeyon/common/js/crypto.js",
            f"{a8_url}/seeyon/common/js/crypto.js?V=V8_1SP2_230116_1705096",
            "http://pp.bosssoft.com.cn:28101/seeyon/common/js/crypto.js?V=V8_1SP2_230116_1705096",
        ]

        last_error = None
        for crypto_url in crypto_urls:
            try:
                cls._crypto_js = cls._fetch_crypto_js(crypto_url)
                return cls._crypto_js
            except Exception as e:
                last_error = e
                continue

        raise Exception(f"加载 crypto.js 失败: {last_error}")

    @classmethod
    def _get_v8_context(cls):
        """获取 MiniRacer V8 上下文（类级别缓存，和 Java V8 引擎行为一致）"""
        if cls._v8_context is not None:
            try:
                if cls._v8_context.eval("typeof CryptoJS") == "object":
                    return cls._v8_context
            except Exception:
                pass
            cls._v8_context = None

        from py_mini_racer import py_mini_racer

        last_error = None
        for force_refresh in (False, True):
            try:
                crypto_js = cls._get_crypto_js(force_refresh=force_refresh)
                ctx = py_mini_racer.MiniRacer()
                ctx.eval(crypto_js)
                if ctx.eval("typeof CryptoJS") != "object":
                    raise Exception("crypto.js 加载后未定义 CryptoJS")
                ctx.eval("""
function encryptPassword(oPwd, _SecuritySeed) {
    return CryptoJS.DES.encrypt(CryptoJS.enc.Utf8.parse(oPwd), _SecuritySeed).toString();
}
""")
                cls._v8_context = ctx
                return cls._v8_context
            except Exception as e:
                last_error = e
                cls._v8_context = None
                continue

        raise Exception(f"初始化加密引擎失败: {last_error}")

    @classmethod
    def _encrypt_password(cls, password: str, security_seed: str) -> str:
        """使用 MiniRacer V8 引擎加密密码，和 Java A8LoginUtils.encryptPwd() 完全一致"""
        ctx = cls._get_v8_context()
        return ctx.call("encryptPassword", password, security_seed)

    @classmethod
    def login(cls, username: str, password: str) -> str:
        """
        单次登录，返回 Cookie
        和 Java A8LoginUtils.login() 完全一致的实现
        使用 Python requests 确保行为一致
        """
        import requests
        import re

        a8_url = cls._cache.get("a8_url", A8_URL)
        base_url = a8_url.rstrip("/")

        # 1. 获取 SecuritySeed 和初始 Cookie（同一次请求，和 Java 保持一致）
        session = requests.Session()
        response = session.get(f"{base_url}/seeyon/main.do", timeout=30)
        response.raise_for_status()

        # 提取 SecuritySeed
        pattern = r"_SecuritySeed\s*=\s*'([0-9-]+)'"
        matcher = re.search(pattern, response.text)
        if not matcher:
            raise Exception("未找到安全种子 (SecuritySeed)")

        security_seed = matcher.group(1)
        logger.debug(f"获取到 SecuritySeed: {security_seed}")

        # 获取所有 Cookie（和 Java getCookieFromResponse 一致）
        # Java 代码格式: JSESSIONID=xxx; ts=yyy; (注意分号后有空格)
        cookies_list = []
        for name, value in session.cookies.items():
            cookies_list.append(f"{name}={value}")
        seed_cookie = "; ".join(cookies_list)
        if not seed_cookie:
            raise Exception("未获取到 Cookie")
        logger.debug(f"获取到 Seed Cookie: {seed_cookie}")

        # 2. 加密密码（和 Java encryptPwd() 完全一致）
        encrypt_pwd = cls._encrypt_password(password, security_seed)
        logger.debug(f"加密后的密码: {encrypt_pwd}")

        # 3. POST 登录（和 Java login() 完全一致）
        # 构建表单数据，使用 URLEncodeUtil.encodeAll 相同的编码逻辑
        import urllib.parse

        form_data = {
            "authorization": "",
            "login.timezone": "GMT+8:00",
            "province": "",
            "city": "",
            "redirect_url": "",
            "token_login_app_id": "",
            "token_login_third_user_id": "",
            "request_auth_authenticator": "",
            "rectangle": "",
            "login_username": username,
            "trustdo_type": "",
            "login_password": encrypt_pwd,
            "login_validatePwdStrength": "3",
            "selGroup": "",
            "phone_number": "",
            "login_smsVerifyCode": "",
            "trustdo_type": "",  # 重复字段
            "random": "",
            "fontSize": "12",
            "screenWidth": "1920",
            "screenHeight": "1080",
        }
        encoded_data = urllib.parse.urlencode(form_data, safe="")

        headers = {
            "Cookie": seed_cookie,
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": f"{base_url}/seeyon/main.do",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        }

        login_response = requests.post(
            f"{base_url}/seeyon/main.do?method=login",
            data=encoded_data,
            headers=headers,
            allow_redirects=False,
            timeout=30,
        )

        # 解析响应
        login_ok = login_response.headers.get("loginok", "")
        login_error = login_response.headers.get("loginerror", "")

        if login_ok.lower() != "ok":
            raise Exception(
                f"A8 登录失败：loginok={login_ok}, loginerror={login_error}"
            )

        # 获取新的 JSESSIONID
        new_jsessionid = login_response.cookies.get("JSESSIONID", "")
        if not new_jsessionid:
            raise Exception("A8 登录失败：未获取到新的 JSESSIONID Cookie")

        new_cookie = f"JSESSIONID={new_jsessionid}"

        logger.info(f"A8 登录成功，用户: {username}")
        return new_cookie

    @classmethod
    def login_with_cache(cls, username: str, password: str, force_refresh: bool = False) -> str:
        """
        带缓存的登录，避免频繁请求
        force_refresh: True 时强制重新登录获取最新 cookie
        """
        cache_key = f"{username}"
        print(
            f"DEBUG login_with_cache: username={username}, force_refresh={force_refresh}, cache_keys={list(cls._cache.keys())}"
        )

        # 强制刷新时跳过缓存检查
        if not force_refresh:
            # 检查缓存是否有效（1小时过期）
            if cache_key in cls._cache:
                print(f"DEBUG: found cache for {username}")
                cached = cls._cache[cache_key]
                if time.time() - cached.get("timestamp", 0) < 3600:
                    # 验证 Cookie 是否仍然有效
                    if cls._validate_cookie(cached.get("cookie"), username):
                        logger.info("使用缓存的 A8 Cookie")
                        return cached["cookie"]

        # 重新登录
        print(f"DEBUG: 强制重新登录获取最新 cookie")
        cookie = cls.login(username, password)
        cls._cache[cache_key] = {
            "cookie": cookie,
            "timestamp": time.time(),
        }

        # 持久化到文件
        cls._save_cache_to_file(username, cookie)

        return cookie

    @classmethod
    def _validate_cookie(cls, cookie: str, username: str) -> bool:
        """验证 Cookie 是否有效"""
        try:
            a8_url = cls._cache.get("a8_url", A8_URL)
            base_url = a8_url.rstrip("/")
            headers = {"Cookie": cookie}
            response = requests.get(
                f"{base_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager&rnd=1",
                headers=headers,
                timeout=5,
            )
            return response.status_code == 200
        except Exception:
            return False

    @classmethod
    def _save_cache_to_file(cls, username: str, cookie: str):
        """保存 Cookie 到文件"""
        try:
            COOKIE_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
            cache_data = {}
            if COOKIE_CACHE_FILE.exists():
                cache_data = json.loads(COOKIE_CACHE_FILE.read_text())
            cache_data[username] = {
                "cookie": cookie,
                "timestamp": time.time(),
            }
            COOKIE_CACHE_FILE.write_text(json.dumps(cache_data))
        except Exception as e:
            logger.warning(f"保存 A8 Cookie 缓存失败: {e}")

    @classmethod
    def load_cache_from_file(cls, username: str) -> Optional[str]:
        """从文件加载 Cookie"""
        try:
            if not COOKIE_CACHE_FILE.exists():
                return None
            cache_data = json.loads(COOKIE_CACHE_FILE.read_text())
            cached = cache_data.get(username)
            if cached and time.time() - cached.get("timestamp", 0) < 3600:
                if cls._validate_cookie(cached.get("cookie"), username):
                    return cached["cookie"]
            return None
        except Exception:
            return None


# ============== A8TodoUtils - 待办工具类 ==============


class A8TodoUtils:
    """A8 待办事项工具类"""

    _a8_url = A8_URL

    @classmethod
    def set_a8_url(cls, url: str):
        cls._a8_url = url

    @classmethod
    def get_user_work_hour_todo_list(cls, cookie: str) -> List[Dict]:
        """获取当前用户的工时待办列表"""
        url = f"{cls._a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=pendingAffairExt&rnd=1"
        headers = {"Cookie": cookie}

        response = requests.post(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return []

        try:
            data = response.json()
            items = data.get("data", [])
            # 过滤出工时相关的待办
            return [
                item
                for item in items
                if "工时" in item.get("subject", "")
                or "工时" in item.get("description", "")
            ]
        except Exception:
            return []

    @classmethod
    def get_user_pending_list(
        cls, cookie: str, page: int = 1, size: int = 500
    ) -> List[Dict]:
        url = f"{cls._a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager"
        arguments = json.dumps([{"page": page, "size": size}, {}], ensure_ascii=False)
        form_data = (
            "managerMethod=getPendingList&arguments="
            + urllib.parse.quote(arguments, safe="")
        )
        headers = {
            "Cookie": cookie,
            "Content-Type": "application/x-www-form-urlencoded",
        }
        response = requests.post(url, data=form_data, headers=headers, timeout=15)
        if response.status_code != 200:
            return []
        try:
            payload = response.json()
        except Exception:
            return []

        data = payload.get("data", [])
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            nested = data.get("data", [])
            if isinstance(nested, list):
                return nested
        return []

    @classmethod
    def get_user_pending_affair_ext_list(cls, cookie: str) -> List[Dict]:
        url = (
            f"{cls._a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=pendingAffairExt&rnd=1"
        )
        headers = {"Cookie": cookie}
        response = requests.post(url, headers=headers, timeout=15)
        if response.status_code != 200:
            return []
        try:
            payload = response.json()
            data = payload.get("data", [])
            return data if isinstance(data, list) else []
        except Exception:
            return []

    @classmethod
    def get_user_wait_send_list(
        cls, cookie: str, page: int = 1, size: int = 200
    ) -> List[Dict]:
        list_wait_send_referer = (
            f"{cls._a8_url}/seeyon/collaboration/collaboration.do"
            "?method=listWaitSend&portalId=9095171311972992494&_resourceCode=F01_listWaitSend"
        )
        preload_url = (
            f"{cls._a8_url}/seeyon/portal/sections/tpl/"
            "tpl-vReportResultQueryTemplete.html?V=V8_1SP2_230116_17050914?a=1"
        )
        preload_headers = {
            "Cookie": cookie,
            "X-Requested-With": "XMLHttpRequest",
            "Referer": f"{cls._a8_url}/seeyon/main.do?method=main",
        }
        try:
            requests.get(preload_url, headers=preload_headers, timeout=15)
        except Exception:
            pass

        try:
            requests.get(
                f"{cls._a8_url}/seeyon/ajax.do?managerName=colManager&_={int(time.time() * 1000)}",
                headers={
                    "Cookie": cookie,
                    "X-Requested-With": "XMLHttpRequest",
                    "Referer": list_wait_send_referer,
                },
                timeout=15,
            )
        except Exception:
            pass

        url = f"{cls._a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager"
        query_payload = [
            {"page": page, "size": size},
            {
                "subject": "",
                "importantLevel": "",
                "createDate": "",
                "deduplication": "false",
                "aiProcessing": "false",
                "subState": "",
            },
        ]
        form_data = (
            "managerMethod=getWaitSendList&arguments="
            + urllib.parse.quote(
                json.dumps(query_payload, ensure_ascii=False), safe=""
            )
        )
        headers = {
            "Cookie": cookie,
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            "RequestType": "AJAX",
            "Origin": cls._a8_url,
            "Referer": list_wait_send_referer,
        }
        response = requests.post(url, data=form_data, headers=headers, timeout=15)
        if response.status_code != 200:
            return []
        text = response.text or ""
        if "__LOGOUT" in text:
            return []
        try:
            payload = response.json()
        except Exception:
            return []

        data = payload.get("data", [])
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            nested = data.get("data", [])
            if isinstance(nested, list):
                return nested
        return []

    @classmethod
    def batch_approval(cls, todo_list: List[Dict], cookie: str):
        """批量审批待办"""
        url = f"{cls._a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=pendingAffairExt&rnd=1"
        headers = {
            "Cookie": cookie,
            "Content-Type": "application/x-www-form-urlencoded",
        }

        for todo in todo_list:
            affair_id = todo.get("id")
            if not affair_id:
                continue

            data = {
                "managerMethod": "batchApprove",
                "arguments": f'["{affair_id}"]',
            }

            try:
                requests.post(url, data=data, headers=headers, timeout=10)
            except Exception as e:
                logger.error(f"审批待办 {affair_id} 失败: {e}")


# ============== A8Client - 主客户端 ==============


class A8Client:
    """A8 工时系统客户端"""

    def __init__(
        self,
        a8_url: str = A8_URL,
        auto_ignore_push_warning: bool = False,
        right_id: str = DEFAULT_A8_RIGHT_ID,
        submit_options: Optional[Dict[str, Any]] = None,
    ):
        self.a8_url = a8_url.rstrip("/")
        self.auto_ignore_push_warning = auto_ignore_push_warning
        self.right_id = (right_id or DEFAULT_A8_RIGHT_ID).strip() or DEFAULT_A8_RIGHT_ID
        self.submit_options = DEFAULT_SUBMIT_FLOW_OPTIONS.copy()
        if submit_options:
            for key, default_val in DEFAULT_SUBMIT_FLOW_OPTIONS.items():
                value = submit_options.get(key, default_val)
                if value is None:
                    value = default_val
                self.submit_options[key] = str(value)
        self.session = requests.Session()
        self._session_cookie_seed = ""
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
        )

        A8LoginUtils.set_a8_url(a8_url)
        A8TodoUtils.set_a8_url(a8_url)

    def _login(self, username: str, password: str, force_refresh: bool = False) -> str:
        """登录并返回 Cookie"""
        print(f"  用户名: {username}")
        print(f"  force_refresh: {force_refresh}")
        cookie = A8LoginUtils.login_with_cache(username, password, force_refresh=force_refresh)
        print(f"  Cookie: {cookie[:50]}... (长度: {len(cookie)})")
        return cookie

    def _request(
        self, method: str, url: str, cookie: str, **kwargs
    ) -> requests.Response:
        """发送 HTTP 请求"""
        headers = kwargs.pop("headers", {})
        if cookie and cookie != self._session_cookie_seed:
            host = urllib.parse.urlparse(self.a8_url).hostname or ""
            for item in cookie.split(";"):
                part = item.strip()
                if not part or "=" not in part:
                    continue
                k, v = part.split("=", 1)
                self.session.cookies.set(k.strip(), v.strip(), domain=host)
            self._session_cookie_seed = cookie
        return self.session.request(method, url, headers=headers, **kwargs)

    def _init_portal_context(self, cookie: str) -> None:
        try:
            self._request(
                "GET",
                f"{self.a8_url}/seeyon/main.do?method=main",
                cookie,
                headers={"Referer": f"{self.a8_url}/seeyon/main.do?method=main"},
                timeout=15,
            )
        except Exception:
            pass

    def verify_draft_visible(
        self,
        username: str,
        password: str,
        content_id: str = "",
        content_data_id: str = "",
        template_id: str = "",
        summary: str = "",
        browser_cookie: str = "",
        max_pages: int = 5,
    ) -> Dict[str, Any]:
        if browser_cookie:
            cookie = browser_cookie
        else:
            cookie = self._login(username, password, force_refresh=True)
        self._init_portal_context(cookie)

        max_pages = max(1, min(max_pages, 20))
        candidates: List[Dict[str, Any]] = []
        wait_send_count = 0
        for page in range(1, max_pages + 1):
            page_items = A8TodoUtils.get_user_wait_send_list(cookie, page=page, size=200)
            if not page_items:
                break
            candidates.extend(page_items)
            wait_send_count += len(page_items)
            if len(page_items) < 200:
                break
        col_manager_count = 0
        for page in range(1, max_pages + 1):
            page_items = A8TodoUtils.get_user_pending_list(cookie, page=page, size=500)
            if not page_items:
                break
            candidates.extend(page_items)
            col_manager_count += len(page_items)
            if len(page_items) < 500:
                break
        ext_items = A8TodoUtils.get_user_pending_affair_ext_list(cookie)
        ext_count = len(ext_items)
        if ext_items:
            candidates.extend(ext_items)

        id_set = {str(x) for x in [content_id, content_data_id] if x}
        template_id = (template_id or "").strip()
        summary = (summary or "").strip()

        def _match(item: Dict[str, Any]) -> bool:
            item_id_values = {
                str(item.get("summaryId", "")),
                str(item.get("fromId", "")),
                str(item.get("backFromId", "")),
                str(item.get("formRecordid", "")),
                str(item.get("id", "")),
            }
            id_hit = bool(id_set and (item_id_values & id_set))
            item_template_id = str(item.get("templeteId", "")).strip()
            template_hit = (
                not template_id
                or not item_template_id
                or item_template_id == template_id
            )
            subject = str(item.get("subject", "") or "")
            summary_hit = not summary or (summary in subject)
            if id_hit:
                return True
            return summary_hit and template_hit

        matched = [item for item in candidates if _match(item)]
        candidate_preview = [
            {
                "id": str(item.get("id", "")),
                "summaryId": str(item.get("summaryId", "")),
                "fromId": str(item.get("fromId", "")),
                "backFromId": str(item.get("backFromId", "")),
                "formRecordid": str(item.get("formRecordid", "")),
                "templeteId": str(item.get("templeteId", "")),
                "subject": str(item.get("subject", "")),
            }
            for item in candidates[:5]
        ]
        return {
            "visible": len(matched) > 0,
            "matched_count": len(matched),
            "candidate_count": len(candidates),
            "wait_send_count": wait_send_count,
            "col_manager_count": col_manager_count,
            "pending_affair_ext_count": ext_count,
            "candidate_preview": candidate_preview,
            "matched_items": matched[:20],
        }

    def get_unfilled_workdays(
        self,
        cookie: str,
        start_date: str,
        end_date: str,
    ) -> List[str]:
        """
        获取未填写工时的工作日列表
        调用 A8 的"工作日工时未填报查询"报表
        """
        # 报表 ID: 3098973709647955683
        # 报表查询 ID: 7862466538275884248
        url = f"{self.a8_url}/seeyon/rest/cap4/report/3098973709647955683/query/7862466538275884248/1"

        headers = {
            "Content-Type": "application/json",
            "Referer": f"{self.a8_url}/seeyon/rest/cap4/report/3098973709647955683/7862466538275884248/1/index.html?bizId=3098973709647955683&appId=7862466538275884248",
        }

        query_params = {
            "userConditions": [
                {
                    "aliasTableName": "formson_0494_1",
                    "fieldName": "field0006",
                    "fieldValue": start_date,
                    "leftChar": "(",
                    "operation": "GreatEqual",
                    "rightChar": "",
                    "rowOperation": "and",
                    "fieldType": "TIMESTAMP",
                    "inputType": "date",
                },
                {
                    "aliasTableName": "formson_0494_1",
                    "fieldName": "field0006",
                    "fieldValue": end_date,
                    "leftChar": "",
                    "operation": "LessEqual",
                    "rightChar": ")",
                    "rowOperation": "and",
                    "fieldType": "TIMESTAMP",
                    "inputType": "date",
                },
                {
                    "aliasTableName": "formson_0494_1",
                    "fieldName": "field0017",
                    "fieldValue": [{"id": "6962225325866241176", "name": "否", "value": "0"}],
                    "leftChar": "(",
                    "operation": "Equal",
                    "rightChar": ")",
                    "rowOperation": "and",
                    "fieldType": "DECIMAL",
                    "inputType": "select",
                },
                {
                    "aliasTableName": "formmain_0493_0",
                    "fieldName": "field0024",
                    "fieldValue": "是",
                    "leftChar": "(",
                    "operation": "Like",
                    "rightChar": ")",
                    "rowOperation": "and",
                    "fieldType": "VARCHAR",
                    "inputType": "text",
                },
            ],
            "customOrderFields": [],
            "bizId": "3098973709647955683",
            "appId": "7862466538275884248",
            "_t": str(int(datetime.now().timestamp() * 1000)),
            "isShowCondition": True,
            "schlogId": None,
            "preview": None,
            "conditionId": None,
            "templateId": None,
            "isMobile": False,
            "print": False,
            "bussId": "3098973709647955683",
            "platform": "1",
        }

        payload = {
            "platform": "1",
            "op": "default",
            "queryParams": query_params,
            "pagination": {"page": 1, "pageSize": 200},
            "enableConStyle": True,
        }

        try:
            response = self._request("POST", url, cookie, json=payload, headers=headers)
            logger.info(f"[get_unfilled_workdays] HTTP status={response.status_code}, body={response.text[:500]}")
        except Exception as e:
            logger.error(f"[get_unfilled_workdays] 请求异常: {e}", exc_info=True)
            return []

        if response.status_code != 200:
            logger.error(f"[get_unfilled_workdays] HTTP {response.status_code}, body={response.text[:500]}")
            return []

        try:
            result = response.json()
        except Exception as e:
            logger.error(f"[get_unfilled_workdays] JSON解析失败: {e}, body={response.text[:500]}")
            return []

        code = result.get("code")
        logger.info(f"[get_unfilled_workdays] code={code}, keys={list(result.keys())}")

        if code != "0":
            error_msg = result.get("errorMsg", result.get("message", ""))
            logger.error(f"[get_unfilled_workdays] A8返回code={code}, errorMsg={error_msg}")
            return []

        data_wrapper = result.get("data", {})
        if data_wrapper and data_wrapper.get("success") is False:
            error_msg = data_wrapper.get("errorMsg", "")
            logger.error(f"[get_unfilled_workdays] success=false, errorMsg={error_msg}")
            return []

        data = result.get("data", {}).get("data", {})
        rows = data.get("data", []) if isinstance(data, dict) else []
        logger.info(f"[get_unfilled_workdays] 命中 {len(rows)} 条未填工日记录")

        unfilled_dates = []
        for row in rows:
            row_data = row.get("data", {})
            date_entry = row_data.get("4", {})
            date_value = date_entry.get("v", "") if isinstance(date_entry, dict) else ""
            if date_value and date_value not in unfilled_dates:
                unfilled_dates.append(date_value)

        logger.info(f"[get_unfilled_workdays] 最终未填工日: {unfilled_dates}")
        return sorted(unfilled_dates)

    def get_user_template_list(
        self, username: str, password: str
    ) -> List[Dict[str, Any]]:
        """获取用户的工时模板列表"""
        cookie = self._login(username, password)

        url = f"{self.a8_url}/seeyon/template/template.do?method=templateChoose&category=1,2,66&accountId="
        response = self._request("GET", url, cookie)

        html_content = response.text
        if not html_content:
            raise Exception("获取模板列表失败：HTML 内容为空")

        # 解析 JS 变量
        pattern = r"\$\.ctx\.fillmaps\s*=\s*((?=\{)[^;]+)"
        matcher = re.search(pattern, html_content)
        if not matcher:
            raise Exception("获取模板列表失败：无法解析模板数据")

        try:
            parsed = json.loads(matcher.group(1))
            nodes = parsed.get("tree", [])

            # 查找协同模板分类
            category_id = None
            children_map: Dict[str, List] = {}
            for node in nodes:
                pid = node.get("pId")
                if pid:
                    children_map.setdefault(pid, []).append(node)
                if node.get("name") == "协同模板":
                    category_id = node.get("id")

            if not category_id:
                raise Exception("获取模板列表失败：未找到协同模板分类")

            template_list = children_map.get(category_id, [])
            return [
                {
                    "id": t.get("id"),
                    "name": t.get("name"),
                }
                for t in template_list
            ]
        except Exception as e:
            raise Exception(f"获取模板列表失败: {e}")

    def test_connection(self, username: str, password: str) -> str:
        """测试 A8 连接，验证登录和 URL 是否可用"""
        try:
            cookie = self._login(username, password)
            test_url = f"{self.a8_url}/seeyon/main.do?method=main"
            resp = self._request("GET", test_url, cookie, timeout=15)
            if resp.status_code != 200:
                raise Exception(
                    f"A8 服务 URL 不可用（状态码: {resp.status_code}），"
                    f"请检查 URL 末尾是否包含多余的斜杠"
                )
            return cookie
        except requests.ConnectionError:
            raise Exception("A8 连接测试失败: 无法连接到 A8 服务器，请检查 URL 是否正确")
        except Exception as e:
            if "A8 连接测试失败" in str(e):
                raise
            raise Exception(f"A8 连接测试失败: {e}")

    def send_report_cap4(
        self,
        username: str,
        password: str,
        template_id: str,
        report_detail_list: List[Dict],
        report_summary: str,
        category_map: Dict[str, str],
        save_as_draft: bool = False,
        confirmed: bool = False,
        browser_cookie: str = "",
    ) -> Dict[str, Any]:
        """
        使用 cap4 REST API 发送或暂存工时报告。
        第一优先级对齐 demo-a8-java 的 sendReport 主链路：
        getCreateDetailByTemplateId -> buildSaveEntity -> transferReportDetailDOListToFormson
        -> checkAffairAndLock -> saveOrUpdate -> submitFormData

        兼容 browser_cookie（用户提供的浏览器 cookie）。
        """
        # 参数校验
        if not username:
            raise Exception("A8系统用户名不能为空")
        if not template_id:
            raise Exception("A8系统工时模板ID不能为空")
        if not password:
            raise Exception("A8系统密码不能为空")

        # 优先使用用户提供的浏览器 cookie，绕过脚本登录限制
        if browser_cookie:
            cookie = browser_cookie
            print("\n" + "="*80)
            print("【A8提交流程】使用用户提供的浏览器cookie")
            print("="*80)
        else:
            print("\n" + "="*80)
            print("【A8提交流程】步骤0: 强制重新登录 A8")
            print("="*80)
            cookie = self._login(username, password, force_refresh=True)
        self._init_portal_context(cookie)

        # 与 Java 逻辑一致：若未确认但配置了自动忽略提示，则自动确认
        confirmed = confirmed or self.auto_ignore_push_warning

        print("\n" + "-"*80)
        print("【步骤1】获取 CollaborationInfo")
        print(f"  URL: {self.a8_url}/seeyon/collaboration/collaboration.do")
        print(f"  Query: method=newColl&from=templateNewColl&templateId={template_id}")
        print(f"  Cookie: {cookie[:50]}...")
        collab_info = self._get_collaboration_info(template_id, cookie)
        print(f"  collab_info 完整内容: {json.dumps(collab_info, ensure_ascii=False)}")
        print(f"  返回: summary_id={collab_info.get('summary_id')}")
        print(f"        form_record_id={collab_info.get('form_record_id')}")
        print(f"        form_app_id={collab_info.get('form_app_id')}")
        print(f"        body_type={collab_info.get('body_type')}")
        print("-"*80)

        print("\n" + "-"*80)
        print("【步骤2】获取 Cap4 表单初始数据 (Java: getCreateDetailByTemplateId)")
        print(f"  URL: {self.a8_url}/seeyon/rest/cap4/form/createOrEdit")
        print(f"  rightId: {self.right_id} (配置/默认)")
        print(f"  moduleId: {template_id} (用户选择)")
        create_res = self._get_create_detail_by_template_id(template_id, self.right_id, cookie)
        data_detail = create_res.get("data", {}).get("data", {})
        content = data_detail.get("content", {})
        views = data_detail.get("views", [{}])
        print(f"  返回: content.id={content.get('id')}")
        print(f"        content.contentDataId={content.get('contentDataId')}")
        print(f"        views[0].rightId={views[0].get('rightId') if views else 'N/A'}")
        print("-"*80)

        print("\n" + "-"*80)
        print("【步骤3】构建 saveEntity (Java: buildSaveEntity + transferReportDetailDOListToFormson)")
        print(f"  template_id: {template_id}")
        print(f"  report_summary: {report_summary}")
        print(f"  save_as_draft: {save_as_draft}")
        print(f"  工时条目数: {len(report_detail_list)}")
        save_entity = self._build_save_entity(
            collab_info,
            create_res,
            template_id,
            category_map,
            report_detail_list,
            report_summary,
            save_as_draft,
            confirmed,
            cookie,
        )

        # 与 _submit_form_data 保持一致，兼容大小写键名
        if save_as_draft:
            save_entity["content"]["SaveType"] = "5"
            save_entity["content"]["OptType"] = "saveAs"
            save_entity["content"]["saveType"] = "5"
            save_entity["content"]["optType"] = "saveAs"
            save_entity["content"]["NeedCheckRule"] = "0"
            save_entity["content"]["needCheckRule"] = "0"
        else:
            save_entity["content"]["SaveType"] = "1"
            save_entity["content"].pop("OptType", None)
            save_entity["content"]["saveType"] = "1"
            save_entity["content"]["optType"] = ""
            save_entity["content"]["NeedCheckRule"] = "1"
            save_entity["content"]["needCheckRule"] = "1"
        print(f"  构建完成: moduleId={save_entity.get('content', {}).get('moduleId')}")
        print("-"*80)

        print("\n" + "-"*80)
        print("【步骤4】检查事务并加锁 (checkAffairAndLock4NewColJson)")
        print(f"  URL: {self.a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager")
        print(f"  managerMethod: checkAffairAndLock4NewColJson")
        print(f"  arguments: [\"{collab_info.get('summary_id')}\", \"false\"]")
        self._check_affair_and_lock(collab_info, cookie)
        print("  返回: 加锁成功")
        print("-"*80)

        print("\n" + "-"*80)
        print("【步骤5】保存表单数据 (Java: saveOrUpdate)")
        print(f"  URL: {self.a8_url}/seeyon/rest/cap4/form/saveOrUpdate")
        save_content = self._save_or_update(save_entity, cookie)
        save_result = {"content": save_content or {}}
        print(f"  save_result.content: {json.dumps(save_result.get('content', {}), ensure_ascii=False)[:500]}")
        print("-"*80)

        print("\n" + "-"*80)
        print("【步骤6】提交协同表单")
        submit_meta = self._submit_form_data(collab_info, save_entity, save_result, cookie)
        print("  返回: 提交成功")
        print("-"*80)

        content_id = None
        content_data_id = None
        content_obj = save_result.get("content", {})
        if isinstance(content_obj, dict):
            content_id = content_obj.get("id")
            content_data_id = content_obj.get("contentDataId")
        summary_id = submit_meta.get("summary_id") if isinstance(submit_meta, dict) else None

        print("\n" + "="*80)
        if save_as_draft:
            print("【A8保存待发完成】")
        else:
            print("【A8正式提交完成】")
        print(f"  content_id: {content_id}")
        print(f"  content_data_id: {content_data_id}")
        if save_as_draft:
            print("  用户可在 A8 系统【待发】中查看并手动发送")
        else:
            print("  用户可在 A8 系统中查看已发起流程")
        print("="*80 + "\n")

        return {
            "success": True,
            "message": "工时报告已保存到待发，请在 A8 系统【待发】中查看并手动发送"
            if save_as_draft
            else "工时报告已正式提交，请在 A8 系统中查看流程",
            "data": {
                "content_id": content_id,
                "content_data_id": content_data_id,
                "summary_id": summary_id,
            },
        }

    def _get_cap4_create_data(self, template_id: str, cookie: str) -> Optional[Dict]:
        """获取 cap4 表单初始数据（与 Java getCreateDetailByTemplateId 一致）"""
        url = f"{self.a8_url}/seeyon/rest/cap4/form/createOrEdit"
        params = {
            "_r": "v",
            "type": "create",
            "rightId": self.right_id,
            "moduleId": template_id,
            "subState": "",
            "isSubFlow": "false",
            "moduleType": "1",
            "sourceType": "",
            "sourceId": "",
            "nocache": "1",
            "operateType": "0",
            "forceDb": True,
        }
        # Referer 中也需要包含 rightId，与 Java 一致
        headers = {
            "Content-Type": "application/json",
            "Referer": f"{self.a8_url}/seeyon/common/cap4/template/display/pc/form/dist/index.html?_r=v&type=create&rightId={self.right_id}&moduleId={template_id}&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1",
        }
        response = self._request("POST", url, cookie, json=params, headers=headers)
        if response.status_code != 200:
            print(f"  错误: HTTP {response.status_code}")
            return None
        try:
            res_json = response.json()
            # 处理响应格式:
            # {"code": 0, "data": {"success": 1, "code": "200", "message": "操作成功!", "data": {...}}}
            # 真正的数据在 res_json.get("data", {}).get("data", {})
            data_obj = res_json.get("data", {})
            if data_obj.get("success") == 1 and data_obj.get("code") == "200":
                # 成功返回，实际数据在 data_obj.get("data", {})
                print(f"  响应: success={data_obj.get('success')}, code={data_obj.get('code')}, message={data_obj.get('message')}")
                result_data = data_obj.get("data", {})
                print(f"  createOrEdit 返回完整数据: {json.dumps(result_data, ensure_ascii=False)[:1500]}")
                return result_data
            elif data_obj.get("success") == 3:
                # 失败情况
                print(f"  错误: success={data_obj.get('success')}, code={data_obj.get('code')}, message={data_obj.get('message')}")
                raise Exception(f"获取 cap4 表单数据失败: {data_obj.get('message', '未知错误')}")
        except Exception as e:
            if "获取 cap4 表单数据失败" in str(e):
                raise
            print(f"DEBUG _get_cap4_create_data parse error: {e}")
        return None

    def _build_cap4_save_entity(
        self,
        create_res: Dict,
        template_id: str,
        category_map: Dict[str, str],
        report_detail_list: List[Dict],
        report_summary: str,
        save_as_draft: bool = False,
        collab_info: Dict = None,
    ) -> Dict:
        """构建 cap4 保存实体"""
        # 从 create_res 中获取必要的数据
        # 注意：返回的数据结构是 create_res.content 而不是 contentData
        content_data = create_res.get("content", {})
        view_info = create_res.get("viewInfo", {})
        views_list = create_res.get("views", [])

        # 从 views 中获取正确的 rightId（第一个 view 的 rightId）
        # 如果获取失败则使用配置默认值（与 Java 常量一致）
        referer_right_id = (
            (collab_info or {}).get("colMainData", {}).get("formViewOperation", "")
            if isinstance(collab_info, dict)
            else ""
        ) or self.right_id
        if views_list and isinstance(views_list, list) and len(views_list) > 0:
            view_right = views_list[0].get("rightId", "") or ""
            if "." in view_right and "_" in view_right:
                referer_right_id = view_right
        content_right_id = content_data.get("rightId", "")
        if not content_right_id:
            try:
                if "." in referer_right_id and "_" in referer_right_id:
                    content_right_id = referer_right_id.split(".", 1)[1].split("_", 1)[0]
            except Exception:
                pass
        if not content_right_id:
            content_right_id = referer_right_id

        # 生成 requestId
        request_id = str(uuid.uuid4()).replace("-", "")

        # 获取 content.id 和 contentDataId（它们是两个不同的字段）
        content_id = content_data.get("id", "")
        content_data_id = content_data.get("contentDataId", "")
        # 使用 collab_info 中的 summary_id（与 Java line 719 一致，不区分 saveType）
        module_id = collab_info.get("summary_id", "") if collab_info else ""
        collab_subject = ""
        if isinstance(collab_info, dict):
            collab_subject = (
                collab_info.get("colMainData", {}).get("subject", "") or ""
            )

        # 构建 content
        content = {
            "moduleTemplateId": template_id,
            "contentTemplateId": content_data.get("contentTemplateId", ""),
            "contentType": content_data.get("contentType", "20"),
            "moduleId": module_id,  # 使用实际的 moduleId
            "title": collab_subject or f"工时报告-{datetime.now().strftime('%Y-%m-%d')}",
            "rightId": content_right_id,  # 与浏览器请求保持一致：短 rightId
            "viewId": view_info.get("viewId", "2347691809210188539"),
            "moduleType": "1",
            "isMerge": "1",
            # 保存为草稿时，不检查规则（与 Java line 701 一致）
            "needCheckRule": "0" if save_as_draft else "1",
            "needDataUnique": "1",
            "needAutoCollect": "1",
            "needSn": "0",
            "needCheckCustom": "1",
            "allowQRScan": False,
            "barCode": False,
            "hasHtmlSignature": 0,
            "supportIntelligentCheck": True,
            "requestId": request_id,
            "multiEdit": False,
            # 与 Java line 706-712 一致：saveType="5" AND optType="saveAs" 为保存草稿
            "saveType": "5" if save_as_draft else "1",
            "optType": "saveAs" if save_as_draft else "",
            "checkNull": "1" if not save_as_draft else "0",
        }

        # 分别设置 id 和 contentDataId（它们是不同的字段）
        if content_id:
            content["id"] = content_id
        if content_data_id:
            content["contentDataId"] = content_data_id

        # 构建 form 数据
        form_data = self._build_cap4_form_data(
            report_detail_list, report_summary, category_map
        )

        # 构建子表数据（formson_0472 - 任务进度）
        son_data = self._build_cap4_son_data(report_detail_list, create_res)

        save_entity = {
            "content": content,
            "attachments": [],
            "formmain_0471": form_data,
            "formson_0472": son_data,  # 任务进度子表
            "pageInfo": {"formson_0472": {"size": 20, "page": 1}},  # 分页信息
            "__right_id_for_referer": referer_right_id,
        }

        return save_entity

    def _build_cap4_form_data(
        self,
        report_detail_list: List[Dict],
        report_summary: str,
        category_map: Dict[str, str],
    ) -> Dict:
        """构建 cap4 表单数据"""
        # 合并所有报告详情为工时描述
        work_descriptions = []
        total_hours = 0.0

        for detail in report_detail_list:
            desc = detail.get("description", "")
            hours = detail.get("cost_hours", 0) or detail.get("cost_time", 0)
            if desc:
                work_descriptions.append(desc)
            total_hours += float(hours) if hours else 0

        # 如果没有详情，使用 summary
        if not work_descriptions and report_summary:
            work_descriptions.append(report_summary)

        description = "\n\n".join(work_descriptions)[:500] if work_descriptions else ""

        # 构建表单字段（基于用户真实提交流程）
        form_data = {
            "field0039": "工时报告",  # 工时类型
            "field0002": "1410950901448590867",  # 用户ID
            "field0001": datetime.now().strftime("%Y-%m-%d"),  # 填报日期
            "field0085": "58527",  # 填报人工号
            "field0019": "",  # 单据编号
            "field0087": "博思集团/福建博思软件/医疗智慧财务研发中心/前端研发部（医疗智慧）",  # 填报人部门归属
            "field0052": "",  # 填写提示
            "field0158": "-2442942261120252930",  # 是否项目工时
            "field0003": "基于云计算与AI技术的智慧报账平台研究及应用",  # 项目名称
            "field0020": "BS-ZY20250206004",  # 项目编号
            "field0075": "博思集团/福建博思软件/医疗智慧财务研发中心/医疗协同研发部",  # 项目隶属部门
            "field0044": "-7016313032674425964",  # 项目状态
            "field0081": "-8113173773332954638",  # 项目类型
            "field0079": "5048688725619789059,-3295446132609563427",  # 项目经理
            "field0130": "4994208534852791000",  # 项目总监
            "field0102": "开发工程师",  # 项目角色
            "field0028": str(total_hours) if total_hours else "8.0",  # 工时合计
            "field0004": description or report_summary or "日常工作",  # 报告内容
            "field0106": "",  # 提示
        }

        # 如果有分类映射，更新对应字段
        for field_key, category in category_map.items():
            if field_key in form_data:
                form_data[field_key] = category

        return form_data

    def _build_cap4_son_data(
        self,
        report_detail_list: List[Dict],
        create_res: Dict,
    ) -> List[Dict]:
        """
        构建 cap4 子表数据（任务进度 formson_0472）
        每条报告详情对应子表的一行
        基于用户真实提交的数据格式
        """
        # 从create_res获取子表的初始行recordId
        table_info = create_res.get("tableInfo", {})
        formson = table_info.get("formson", [])
        initial_record_id = None
        for son in formson:
            if son.get("tableName") == "formson_0472":
                page_data = son.get("pageData", {})
                items = page_data.get("items", [])
                if items:
                    initial_record_id = items[0].get("recordId")
                break

        son_rows = []
        group_sort = 1

        for detail in report_detail_list:
            activity_date = detail.get("activity_date", "") or datetime.now().strftime(
                "%Y-%m-%d"
            )
            hours = detail.get("cost_hours", 0) or detail.get("cost_time", 0) or 8.0
            description = (
                detail.get("description", "") or detail.get("work_content", "") or ""
            )
            job_type = (
                detail.get("job_type", "") or detail.get("work_category", "") or "开发"
            )

            # 使用初始行的recordId，或者生成一个新的负数ID
            if initial_record_id and group_sort == 1:
                row_id = initial_record_id
            else:
                row_id = -int(datetime.now().timestamp() * 1000) - group_sort

            # 构建子表行数据 - 基于真实提交格式
            son_row = {
                "id": str(row_id),
                "groupSort": group_sort,
                "field0010": "1",  # 序号
                "field0134": "-7186384364611219542",  # 任务类型（开发）
                "field0012": "产品前端研发设计与编码",  # 任务名称
                "field0168": "2026-12-31",  # 计划完成日期
                "field0160": "0",  # 任务完成比
                "field0166": "",  # 实际任务工时
                "field0127": str(float(hours)),  # 已投入工时
                "field0049": activity_date,  # 工时日期
                "field0053": str(int(float(hours))),  # 投入工时
                "field0152": "1",  # 投入人天
                "field0064": description,  # 工时描述
                "field0027": "",  # 成果文件
                "field0375": "",  # 任务类型-致新
                "field0360": "",  # 客户
                "field0363": "",  # 产品名称
                "field0370": "",  # 任务产品线二级
                "field0361": "",  # 工作方式
            }
            son_rows.append(son_row)
            group_sort += 1

        return son_rows

    def _save_cap4_form(self, save_entity: Dict, cookie: str) -> Dict:
        """保存 cap4 表单数据（right_id 从 save_entity.content.rightId 获取）"""
        template_id = save_entity["content"].get("moduleTemplateId", "")
        right_id = save_entity["content"].get("rightId", "")
        referer_right_id = save_entity.get("__right_id_for_referer", right_id)

        url = f"{self.a8_url}/seeyon/rest/cap4/form/saveOrUpdate"
        headers = {
            "Content-Type": "application/json;charset=UTF-8",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en,zh-CN;q=0.9,zh;q=0.8",
            "Referer": f"{self.a8_url}/seeyon/common/cap4/template/display/pc/form/dist/index.html?_r=v&type=create&rightId={referer_right_id}&moduleId={template_id}&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1",
            "Origin": self.a8_url,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
            "Cookie": cookie,
        }
        save_payload = {k: v for k, v in save_entity.items() if not str(k).startswith("__")}

        response = self._request("POST", url, cookie, json=save_payload, headers=headers)

        if response.status_code != 200:
            raise Exception(f"保存表单数据失败: HTTP {response.status_code}")

        result = response.json()
        print(f"  请求: rightId={right_id}, templateId={template_id}")
        print(f"  请求体: {json.dumps(save_payload, ensure_ascii=False)}")
        data = result.get("data", {})
        success = data.get("success", 0)
        code = data.get("code", "")
        message = data.get("message", "")

        # cap4 API 返回码:
        # success=1: 成功
        # success=0: 失败
        # success=3: 验证警告（可能需要确认）或出错
        # success=4: 操作异常（如 1003 错误码）
        if success == 0:
            raise Exception(f"保存表单数据失败: {message}")

        # success != 1 表示失败（与 Java 逻辑一致）
        if success != 1:
            error_msg = (
                f"保存表单数据失败: success={success}, code={code}, message={message}"
            )
            if code == "3003":
                raise Exception(f"数据校验错误: {message}")
            elif code == "3006":
                raise Exception(f"无权操作，请重新登录: {message}")
            elif code == "1003":
                raise Exception(f"操作异常: {message}")
            else:
                raise Exception(error_msg)

        # success=1 成功
        return data.get("data", {}) or {}

    def send_report(
        self,
        username: str,
        password: str,
        template_id: str,
        report_detail_list: List[Dict],
        report_summary: str,
        category_map: Dict[str, str],
        save_as_draft: bool = False,
        confirmed: bool = False,
    ) -> Dict[str, Any]:
        """
        发送或暂存工时报告
        """
        # 参数校验（与 Java 一致）
        if not username:
            raise Exception("A8系统用户名不能为空")
        if not password:
            raise Exception("A8系统密码不能为空")
        if not template_id:
            raise Exception("A8系统工时模板ID不能为空")

        # 若未确认但存在配置自动确认，则自动确认（与 Java line 126 一致）
        confirmed = confirmed or self.auto_ignore_push_warning

        cookie = self._login(username, password)

        # 1. 获取 CollaborationInfo
        collab_info = self._get_collaboration_info(template_id, cookie)

        # 2. 获取模板创建详情（使用配置的 right_id）
        create_res = self._get_create_detail_by_template_id(
            template_id, self.right_id, cookie
        )

        # 3. 构建保存实体
        save_entity = self._build_save_entity(
            collab_info,
            create_res,
            template_id,
            category_map,
            report_detail_list,
            report_summary,
            save_as_draft,
            confirmed,
            cookie,
        )

        # 4. 检查事务锁
        self._check_affair_and_lock(collab_info, cookie)

        # 5. 保存表单数据
        save_result = self._save_or_update(save_entity, cookie)

        # 6. 提交表单
        self._submit_form_data(collab_info, save_entity, save_result, cookie)

        return {
            "success": True,
            "message": "工时报告提交成功",
            "data": {
                "content_id": save_result.get("id"),
                "content_data_id": save_entity["content"].get("contentDataId"),
            },
        }

    def _get_collaboration_info(self, template_id: str, cookie: str) -> Dict:
        """获取协同信息（与 Java getCollaborationInfo 一致）"""
        # 与 Java line 411 一致：系统模板使用 bizconfig，自定义模板使用 templateNewColl
        # 由于模板 ID 现在动态获取，统一使用 templateNewColl（用户选择的都是自定义模板）
        from_type = "templateNewColl"
        url = f"{self.a8_url}/seeyon/collaboration/collaboration.do?method=newColl&from={from_type}&templateId={template_id}"
        response = self._request("GET", url, cookie)
        html = response.text

        collab_info = {}

        # 解析关键变量（与 Java 一致，正则匹配失败时抛出异常）
        summary_id = self._get_single_value_by_regexp(
            html, r"var\s+summaryId\s*=\s*\"([0-9-]+)\"", "summaryId"
        )
        form_record_id = self._get_single_value_by_regexp(
            html, r"var\s+formRecordid\s*=\s*\"([0-9-]+)\"", "formRecordid"
        )
        # 与 Java line 420 一致：formAppid 正则包含横杠 [0-9-]+
        form_app_id = self._get_single_value_by_regexp(
            html, r"var\s+formAppid\s*=\s*'([0-9-]+)'", "formAppid"
        )
        match_request_token = self._get_single_value_by_regexp(
            html, r"var\s+matchRequestToken\s*=\s*'([^']+)'", "matchRequestToken"
        )
        body_type = self._get_single_value_by_regexp(
            html, r"var\s+bodyType\s*=\s*'([^']+)'", "bodyType"
        )

        collab_info["summary_id"] = summary_id
        collab_info["form_record_id"] = form_record_id
        collab_info["form_app_id"] = form_app_id
        collab_info["body_type"] = body_type

        soup = BeautifulSoup(html, "html.parser")

        # workflow_definition（与 Java getFinalSubmitBaseItemInfoFromHtmlContent 一致）
        null_to_false_keys = {"toReGo", "workflow_last_input"}
        workflow_def = self._get_final_submit_base_item_info(
            soup, "#workflow_definition", null_to_false_keys
        )
        workflow_def["workflow_node_condition_input"] = json.dumps(
            {"matchRequestToken": match_request_token}
        )
        collab_info["workflow_definition"] = workflow_def

        # colMainData
        col_main_data = self._get_final_submit_base_item_info(
            soup, "#colMainData", null_to_false_keys
        )
        collab_info["colMainData"] = col_main_data

        # comment_deal
        comment_deal = self._get_final_submit_base_item_info(
            soup, "#comment_deal", null_to_false_keys
        )
        collab_info["comment_deal"] = comment_deal

        # attFileDomain
        collab_info["attFileDomain"] = []

        # assDocDomain
        collab_info["assDocDomain"] = []

        return collab_info

    def _get_single_value_by_regexp(self, html: str, pattern: str, name: str) -> str:
        """与 Java getSingleValueByRegexp 一致，匹配失败抛出异常"""
        matcher = re.search(pattern, html)
        if matcher:
            return matcher.group(1)
        raise Exception(f"未找到{name}")

    def _get_final_submit_base_item_info(
        self, soup: BeautifulSoup, css_query: str, null_to_false_keys: set
    ) -> Dict:
        """与 Java getFinalSubmitBaseItemInfoFromHtmlContent 一致"""
        result = {}
        elements = soup.select(css_query)
        if not elements:
            return result
        inputs = elements[0].select("input")
        for inp in inputs:
            inp_id = inp.get("id")
            value = inp.get("value", "") or ""
            if not inp_id:
                continue
            # 与 Java 一致：nullToFalseStrKeys 中的字段空值转为 "false"
            if inp_id in null_to_false_keys and not value:
                value = "false"
            result[inp_id] = value
        return result

    def _get_create_detail_by_template_id(
        self, template_id: str, right_id: str, cookie: str
    ) -> Dict:
        """获取模板创建详情（与 Java getCreateDetailByTemplateId 一致）"""
        url = f"{self.a8_url}/seeyon/rest/cap4/form/createOrEdit"

        params = {
            "_r": "v",
            "type": "create",
            "rightId": right_id,
            "moduleId": template_id,
            "subState": "",
            "isSubFlow": "false",
            "moduleType": "1",
            "sourceType": "",
            "sourceId": "",
            "nocache": "1",
            "operateType": "0",
            "forceDb": True,
        }

        # 与 Java 一致：POST + JSON body
        response = self._request("POST", url, cookie, json=params)
        res_json = response.json()

        # 与 Java line 662-664 一致：检查 code
        code = res_json.get("data", {}).get("code", "")
        if code != "200":
            raise Exception(f"获取模板创建信息失败: {res_json}")

        return res_json

    def _build_save_entity(
        self,
        collab_info: Dict,
        create_res: Dict,
        template_id: str,
        category_map: Dict[str, str],
        report_detail_list: List[Dict],
        report_summary: str,
        save_as_draft: bool,
        confirmed: bool,
        cookie: str,
    ) -> Dict:
        """构建保存实体（与 Java buildSaveEntity + transferReportDetailDOListToFormson 一致）"""

        data_detail = create_res.get("data", {}).get("data", {})
        table_info = data_detail.get("tableInfo", {})
        view_info = data_detail.get("viewInfo", {})

        # 与 Java line 684 一致：查找匹配的视图，找不到则抛异常
        current_view_id = view_info.get("viewId")
        views = data_detail.get("views", [])
        if not views:
            raise Exception(
                f"模板视图列表为空，无法获取视图信息。请检查 A8 模板 ID ({template_id}) 是否正确，以及该模板是否有配置视图。"
            )

        matching_views = [v for v in views if v.get("viewId") == current_view_id]
        if not matching_views:
            raise Exception("找不到View信息！")
        current_view = matching_views[0]

        # 构建 content（与 Java line 691-721 一致）
        res_content = data_detail.get("content", {})
        right_id_value = current_view.get("rightId", "")
        view_id_value = current_view.get("viewId", "")

        # 从响应 content 转换为保存的 content 类型（与 Java line 691 一致）
        content = res_content.copy() if res_content else {}

        # 与 Java line 698-714 一致
        content["isMerge"] = "1"
        content["NeedCheckRule"] = "0" if save_as_draft else ("0" if confirmed else "1")
        content["NeedSn"] = "0"
        content["NeedCheckCustom"] = "1"
        # 标题沿用 A8 模板返回值，不在这里覆盖
        content["checkNull"] = "0" if save_as_draft else "1"
        content["moduleTemplateId"] = template_id
        content["moduleId"] = collab_info.get("summary_id", "")
        content["rightId"] = right_id_value
        content["viewId"] = view_id_value

        if save_as_draft:
            content["SaveType"] = "5"
            content["OptType"] = "saveAs"
        else:
            content["SaveType"] = "1"
            # saveType=1 是发送，此时不需要 OptType（与 Java line 711 一致）
            content.pop("OptType", None)

        # 主表字段（与 Java line 725-767 一致）
        res_field_info = table_info.get("formmain", {}).get("fieldInfo", {})
        formmain = {
            "field0039": res_field_info.get("field0039", {}).get("value", ""),
            "field0002": res_field_info.get("field0002", {}).get("value", ""),
            "field0001": datetime.now().strftime("%Y-%m-%d"),
            "field0085": res_field_info.get("field0085", {}).get("value", ""),
            "field0019": "",
            "field0087": res_field_info.get("field0087", {}).get("value", ""),
            "field0052": "",  # 与 Java line 740-741 一致：置空
            "field0158": res_field_info.get("field0158", {}).get("value", ""),
            "field0020": res_field_info.get("field0020", {}).get("value", ""),
            "field0003": res_field_info.get("field0003", {}).get("value", ""),
            "field0075": res_field_info.get("field0075", {}).get("value", ""),
            "field0044": res_field_info.get("field0044", {}).get("value", ""),
            "field0079": res_field_info.get("field0079", {}).get("value", ""),
            "field0081": res_field_info.get("field0081", {}).get("value", ""),
            "field0130": res_field_info.get("field0130", {}).get("value", ""),
            "field0102": res_field_info.get("field0102", {}).get("value", ""),
            "field0028": res_field_info.get("field0028", {}).get("value", ""),
            "field0004": report_summary,
            "field0106": res_field_info.get("field0106", {}).get("value", ""),
        }

        # 子表页信息（与 Java line 771-779 一致）
        page_info = {
            "formson_0472": {
                "page": 1,
                "size": 20,
                "filterFields": [],
                "sortFields": [],
            }
        }

        # 获取工时子表（与 Java line 787 一致）
        res_formson = next(
            (
                fs
                for fs in table_info.get("formson", [])
                if fs.get("tableName") == "formson_0472"
            ),
            None,
        )

        if not res_formson:
            raise Exception("未找到模板表单数据！")

        res_items = res_formson.get("pageData", {}).get("items", [])
        if not res_items:
            raise Exception("模板工时条目为空！")

        # 获取任务类型映射（与 Java line 848-851 一致）
        first_item = res_items[0]
        job_type_enums = first_item.get("field0134", {}).get("enums", [])
        job_type_name_id_map = {
            e.get("showValue", ""): e.get("id", "") for e in job_type_enums
        }

        # 获取关联任务 ID（与 Java line 797-808 一致）
        relation_data = first_item.get("field0012", {}).get("relationData", {})
        # relationData 可能是 dict（已解析的 JSON）或 JSON 字符串
        job_relation_ship_id = None
        if relation_data:
            try:
                if isinstance(relation_data, str):
                    rel_data = json.loads(relation_data)
                else:
                    rel_data = relation_data
                job_relation_ship_id = rel_data.get("relationShipId")
            except Exception:
                pass

        if not job_relation_ship_id:
            raise Exception("未获取到工时条目任务关联关系id！")

        # 聚合工时明细（与 Java mergeReportDetail 一致）
        merged_items = self._merge_report_detail(
            report_detail_list, category_map, job_type_name_id_map
        )

        # 构建初始子表行（与 Java line 810-845 一致）
        formson_items = []
        for item in res_items:
            formson_item = {
                "id": item.get("recordId", ""),
                "groupSort": item.get("groupSort", ""),
                "field0010": item.get("field0010", {}).get("value", ""),
                "field0134": item.get("field0134", {}).get("value", ""),
                "field0012": item.get("field0012", {}).get("value", ""),
                "field0168": item.get("field0168", {}).get("showValue", ""),
                "field0160": item.get("field0160", {}).get("value", ""),
                "field0166": item.get("field0166", {}).get("value", ""),
                "field0049": item.get("field0049", {}).get("showValue", ""),
                "field0127": item.get("field0127", {}).get("value", ""),
                "field0053": item.get("field0053", {}).get("value", ""),
                "field0152": item.get("field0152", {}).get("value", ""),
                "field0064": item.get("field0064", {}).get("value", ""),
                "field0027": item.get("field0027", {}).get("value", ""),
            }
            formson_items.append(formson_item)

        save_entity = {
            "content": content,
            "formmain_0471": formmain,
            "formson_0472": formson_items,
            "pageInfo": page_info,
            "attachments": [],
        }

        # 转换工时明细到子表（与 Java transferReportDetailDOListToFormson 一致）
        transferred_save_entity = self._transfer_report_detail_to_formson(
            collab_info,
            save_entity,
            current_view,
            job_type_name_id_map,
            category_map,
            job_relation_ship_id,
            merged_items,
            report_summary,
            cookie,
        )

        return transferred_save_entity

    def _merge_report_detail(
        self,
        report_detail_list: List[Dict],
        category_map: Dict[str, str],
        job_type_name_id_map: Dict[str, str],
    ) -> List[Dict]:
        """
        合并工时条目，按工时日期、工作类别和问题类别对照结果聚合
        与 Java mergeReportDetail 一致
        """
        from collections import defaultdict

        # 按日期 + 任务类型ID 分组（与 Java line 872 一致）
        grouped: Dict[str, List[Dict]] = defaultdict(list)
        for item in report_detail_list:
            activity_date = item.get("activity_date", "")
            work_cat = item.get("work_category", "")
            problem_cat = item.get("problem_category", "")
            job_type_id = self._get_job_type_id_by_work_category(
                job_type_name_id_map, category_map, work_cat, problem_cat
            )
            group_key = f"{activity_date}{job_type_id}"
            grouped[group_key].append(item)

        result = []
        for key, items in grouped.items():
            first_item = items[0]
            activity_date = first_item.get("activity_date", "")
            work_cat = first_item.get("work_category", "")
            problem_cat = first_item.get("problem_category", "")
            job_type_id = self._get_job_type_id_by_work_category(
                job_type_name_id_map, category_map, work_cat, problem_cat
            )

            # 耗时合计
            cost_time = sum(float(i.get("cost_time", 0)) for i in items)

            # 工时描述合并（与 Java line 886-894 一致）
            work_content_list = []
            for idx, tmp in enumerate(items):
                jira_code = tmp.get("jira_job_code", "")
                work_content = tmp.get("work_content", "")
                remark = tmp.get("remark", "")

                parts = []
                if jira_code:
                    parts.append(f"[{jira_code}] ")
                parts.append(work_content)
                if remark:
                    parts.append(f"\n{remark}")

                line = f"{idx + 1}、{''.join(parts)}"
                work_content_list.append(line)

            description = "\n\n".join(work_content_list)

            result.append(
                {
                    "activity_date": activity_date,
                    "job_type_id": job_type_id,
                    "cost_time": cost_time,
                    "description": description,
                }
            )

        # 按日期排序（与 Java line 900-902 一致）
        result.sort(key=lambda x: x["activity_date"])
        return result

    def _get_job_type_id_by_work_category(
        self,
        job_type_name_id_map: Dict[str, str],
        category_map: Dict[str, str],
        work_category: str,
        problem_category: str,
    ) -> str:
        """
        根据工作类别获取任务类型id
        与 Java getJobTypeIdByWorkCategory 一致
        """
        map_key = f"{work_category}-{problem_category}"
        job_type_name = category_map.get(map_key)
        if job_type_name:
            job_type_id = job_type_name_id_map.get(job_type_name)
            if job_type_id:
                return job_type_id

        default_job_type_id = job_type_name_id_map.get(DEFAULT_JOB_TYPE_NAME)
        if not default_job_type_id:
            raise Exception("未获取到默认任务类型ID")
        return default_job_type_id

    def _transfer_report_detail_to_formson(
        self,
        collab_info: Dict,
        save_entity: Dict,
        views: Dict,
        job_type_name_id_map: Dict[str, str],
        category_map: Dict[str, str],
        job_relation_ship_id: str,
        merged_items: List[Dict],
        report_summary: str,
        cookie: str,
    ) -> Dict:
        """
        报表详情转换为a8工时条目数据（动态新增、删除模板工时条目）
        与 Java transferReportDetailDOListToFormson 一致
        """
        # 预处理工时数据，计算每天投入总工时（与 Java line 921-927 一致）
        day_cost_map: Dict[str, float] = {}
        for item in merged_items:
            date_key = item["activity_date"]
            day_cost_map[date_key] = day_cost_map.get(date_key, 0) + float(
                item["cost_time"]
            )

        # 计算本次提交的总工时
        total_cost = sum(day_cost_map.values())

        formmain = save_entity["formmain_0471"]
        formson_items = save_entity["formson_0472"]

        # 修改主表内容（与 Java line 937-940 一致）
        formmain["field0004"] = report_summary
        formmain["field0028"] = str(total_cost)

        # 模板已创建的条目数量
        created_row_size = len(formson_items)

        # 检查是否需要删除多余的条目（与 Java line 946-957 一致）
        if len(merged_items) < created_row_size:
            current_row_size = created_row_size
            while current_row_size > len(merged_items):
                remove_item_index = current_row_size - 1
                pre_delete_item = formson_items[remove_item_index]
                self._delete_formson_row(
                    collab_info, save_entity, views, pre_delete_item["id"], cookie
                )
                current_row_size -= 1
                formson_items.pop(remove_item_index)

        # 获取首条工时条目作为后续新增条目的模板
        item_template = formson_items[0]

        for i in range(len(merged_items)):
            if i > created_row_size - 1:
                # 模板创建的条目不足，新增（与 Java line 959-967 一致）
                row_data_id = self._add_formson_row(
                    collab_info, save_entity, views, cookie
                )
                # 绑定参与任务关系数据
                self._bind_job_relation_data(
                    save_entity, views, row_data_id, job_relation_ship_id, cookie
                )
                # 拷贝模板值
                new_item = item_template.copy()
                new_item["id"] = row_data_id
                formson_items.append(new_item)

            item = formson_items[i]
            a8_work_hour_item = merged_items[i]

            # 当日已投入工时
            day_cost = day_cost_map.get(a8_work_hour_item["activity_date"], 0)
            item["field0127"] = str(day_cost)

            # 任务类型（与 Java line 976 一致，使用 job_type_id）
            item["field0134"] = a8_work_hour_item["job_type_id"]

            # 本次投入工时
            item["field0053"] = str(a8_work_hour_item["cost_time"])

            # 投入人天（与 Java line 980 一致，向上取整）
            cost_time = a8_work_hour_item["cost_time"]
            item["field0152"] = str(math.ceil(cost_time / A8_HOURS_OF_DAY * 100) / 100)

            # 工时描述
            item["field0064"] = a8_work_hour_item["description"]

            # 工时日期
            item["field0049"] = a8_work_hour_item["activity_date"]

        return save_entity

    def _check_affair_and_lock(self, collab_info: Dict, cookie: str):
        """检查事务并加锁（与 Java checkAffairAndLock4NewColJson 一致）"""
        import secrets

        rnd = abs(int.from_bytes(secrets.token_bytes(4), 'big', signed=True))
        url = f"{self.a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager&rnd={rnd}"
        arguments = json.dumps(
            [collab_info.get("summary_id", ""), "false"],
            ensure_ascii=False,
            separators=(",", ":"),
        )
        data = (
            "managerMethod=checkAffairAndLock4NewColJson&arguments="
            + urllib.parse.quote_plus(arguments, safe="")
        )

        print(f"  请求体: managerMethod=checkAffairAndLock4NewColJson&arguments={arguments}")

        response = self._request(
            "POST",
            url,
            cookie,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

        print(f"  响应: status={response.status_code}, text={response.text[:100] if response.text else 'empty'}")

        # 与 Java line 516-518 一致：检查状态码
        if not response.status_code or response.status_code >= 400:
            raise Exception(f"checkAffairAndLock4NewColJson 请求失败，状态码：{response.status_code}")

        return response

    def _save_or_update(self, save_entity: Dict, cookie: str) -> Dict:
        """保存或更新表单数据（与 Java saveOrUpdate 一致）"""
        template_id = save_entity["content"].get("moduleTemplateId", "")
        right_id = save_entity["content"].get("rightId", "")

        # referer 中使用 save_entity 中的 right_id
        referer = (
            f"{self.a8_url}/seeyon/common/cap4/template/display/pc/form/dist/index.html"
            f"?_r=v&type=create&rightId={right_id}&moduleId={template_id}"
            f"&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1"
        )

        url = f"{self.a8_url}/seeyon/rest/cap4/form/saveOrUpdate"

        response = self._request(
            "POST", url, cookie, json=save_entity, headers={"Referer": referer}
        )

        result = response.json()
        data = result.get("data", {}).get("data", {})
        success = result.get("data", {}).get("success", 0)
        code = result.get("data", {}).get("code", "")

        if success != 1:
            message = result.get("data", {}).get("message", "保存失败")

            # 3003 为需要进一步确认的规则校验警告（与 Java line 369-404 一致）
            if code == "3003":
                err_msg = ""
                try:
                    validate_result = json.loads(data.get("validateResult", "{}"))
                    msgs_list = []
                    warn_msg = validate_result.get("warnMsg", [])
                    if warn_msg:
                        msgs_list.append(warn_msg)
                    fail_msg = validate_result.get("failMsg", [])
                    if fail_msg:
                        msgs_list.append(fail_msg)
                    index = 1
                    for msg_arr in msgs_list:
                        for msg in msg_arr:
                            tips = msg.get("tips", "")
                            err_msg += f"{index}、{tips}\n"
                            index += 1
                except Exception:
                    err_msg = message

                raise Exception(
                    f"保存表单数据失败: 保存请求ID[{save_entity['content'].get('requestId', '')}], 原因：{err_msg}"
                )

            raise Exception(
                f"保存表单数据失败: 保存请求ID[{save_entity['content'].get('requestId', '')}], 原因：{message}"
            )

        return data.get("content", {})

    def _load_savedraft_template_payload(self) -> Optional[Dict[str, Any]]:
        root = Path(__file__).resolve().parents[3]
        candidates = [root / "doc" / "提交记录" / "log.md"]
        candidates.extend(root.glob("doc/**/log.md"))
        seen = set()
        for path in candidates:
            if path in seen or not path.exists():
                continue
            seen.add(path)
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
                match = re.search(r"CSRFTOKEN=&_json_params=([^']+)'", text)
                if not match:
                    continue
                return json.loads(urllib.parse.unquote_plus(match.group(1)))
            except Exception:
                continue
        return None

    def _build_savedraft_payload_from_template(
        self,
        template_payload: Dict[str, Any],
        collab_info: Dict,
        save_entity: Dict,
        save_result: Dict,
        dead_line_date_time: str,
    ) -> Dict[str, Any]:
        payload = json.loads(json.dumps(template_payload, ensure_ascii=False))
        content = save_entity.get("content", {})
        save_content = save_result.get("content", {}) if isinstance(save_result, dict) else {}
        save_id = save_content.get("id", "") if isinstance(save_content, dict) else ""
        summary_id = collab_info.get("summary_id", "")
        collab_col_main = collab_info.get("colMainData", {})
        workflow_definition = collab_info.get("workflow_definition", {})

        payload["workflow_definition"] = workflow_definition.copy() if isinstance(workflow_definition, dict) else {}
        payload["workflow_definition"]["toReGo"] = ""
        payload["workflow_definition"]["workflow_last_input"] = ""
        payload["workflow_definition"]["workflow_node_condition_input"] = ""
        payload["assDocDomain"] = collab_info.get("assDocDomain", [])
        payload["attFileDomain"] = collab_info.get("attFileDomain", [])

        col_main = payload.get("colMainData", {})
        col_main["id"] = summary_id
        col_main["curTemId"] = content.get("moduleTemplateId", "")
        col_main["formRecordid"] = content.get("contentDataId", "")
        col_main["contentSaveId"] = save_id
        col_main["contentDataId"] = content.get("contentDataId", "")
        col_main["contentTemplateId"] = content.get("contentTemplateId", "")
        col_main["contentRightId"] = content.get("rightId", "")
        col_main["contentZWID"] = save_id
        col_main["saveAsFlag"] = "saveAsDraft"
        col_main["bodyType"] = collab_info.get("body_type", col_main.get("bodyType", ""))
        col_main["formViewOperation"] = collab_col_main.get(
            "formViewOperation", col_main.get("formViewOperation", "")
        )
        col_main["createDate"] = collab_col_main.get("createDate", col_main.get("createDate", ""))
        col_main["deadLineDateTimeHidden"] = collab_col_main.get(
            "deadLineDateTimeHidden", col_main.get("deadLineDateTimeHidden", "")
        )
        if dead_line_date_time:
            col_main["deadLineDateTime"] = dead_line_date_time
        payload["colMainData"] = col_main

        comment_deal = payload.get("comment_deal", {})
        comment_deal["moduleId"] = summary_id
        comment_deal["content_coll"] = ""
        payload["comment_deal"] = comment_deal
        return payload

    def _submit_form_data(
        self,
        collab_info: Dict,
        save_entity: Dict,
        save_result: Dict,
        cookie: str,
    ) -> Dict[str, Any]:
        """提交表单数据（与 Java submitFormData 一致）"""
        workflow_def = collab_info.get("workflow_definition", {}).copy()
        col_main_data = collab_info.get("colMainData", {}).copy()
        comment_deal = collab_info.get("comment_deal", {}).copy()

        content = save_entity["content"]
        summary_id = collab_info.get("summary_id", "")

        # 替换关键数据（与 Java line 264-274 一致）
        comment_deal["moduleId"] = summary_id
        comment_deal["content_coll"] = ""

        save_content = save_result.get("content", {})
        save_id = save_content.get("id", "") if isinstance(save_content, dict) else ""
        col_main_data["formRecordid"] = content.get("contentDataId", "")
        col_main_data["contentSaveId"] = save_id
        col_main_data["contentDataId"] = content.get("contentDataId", "")
        col_main_data["contentTemplateId"] = content.get("contentTemplateId", "")
        col_main_data["contentRightId"] = content.get("rightId", "")
        col_main_data["contentZWID"] = save_id

        col_main_data["bodyType"] = collab_info.get("body_type", "")

        # 流程默认值（与 Java line 277-308 一致）
        col_main_data["processTermType"] = self.submit_options["process_term_type"]
        col_main_data["processTermType_select"] = self.submit_options["process_term_type"]
        col_main_data["processTermType_text"] = self.submit_options["process_term_type_text"]
        col_main_data["processTermTypeCheck"] = None

        col_main_data["importantLevel"] = self.submit_options["important_level"]
        col_main_data["importantLevel_select"] = self.submit_options["important_level"]
        col_main_data["importantLevel_text"] = self.submit_options["important_level_text"]

        col_main_data["deadlineTemplate"] = self.submit_options["deadline_template"]
        col_main_data["deadlineTemplate_select"] = self.submit_options["deadline_template"]
        col_main_data["deadlineTemplate_text"] = self.submit_options["deadline_template_text"]

        col_main_data["colPigeonhole"] = self.submit_options["col_pigeonhole"]
        col_main_data["colPigeonhole_select"] = self.submit_options["col_pigeonhole"]
        col_main_data["colPigeonhole_text"] = self.submit_options["col_pigeonhole_text"]

        col_main_data["advanceRemind"] = self.submit_options["advance_remind"]
        col_main_data["advanceRemind_select"] = self.submit_options["advance_remind"]
        col_main_data["advanceRemind_text"] = self.submit_options["advance_remind_text"]

        col_main_data["remindInterval"] = self.submit_options["remind_interval"]

        col_main_data["mergeIgnoreCommentRequired"] = None
        col_main_data["mergeContentLast"] = None
        col_main_data["mergeAttitudeLast"] = None
        col_main_data["mergeAttitudeDefault"] = None
        col_main_data["canStartMerge"] = None
        col_main_data["canEdit"] = None
        col_main_data["canAnyDealMerge"] = None
        col_main_data["radiopart"] = None
        col_main_data["canTrackWorkFlow"] = "0"

        # 草稿判断（与 Java line 313 一致：saveType="5" AND optType="saveAs"）
        save_type = content.get("saveType") or content.get("SaveType") or "1"
        opt_type = content.get("optType")
        if opt_type is None:
            opt_type = content.get("OptType", "")
        save_as_draft = save_type == "5" and opt_type == "saveAs"

        method = "send"
        if save_as_draft:
            method = "saveDraft"
            col_main_data["saveAsFlag"] = "saveAsDraft"
            workflow_def["toReGo"] = ""
            workflow_def["workflow_last_input"] = ""
            workflow_def["workflow_node_condition_input"] = ""
            if not col_main_data.get("deadLineDateTime"):
                hidden = str(col_main_data.get("deadLineDateTimeHidden", "")).strip()
                if hidden:
                    try:
                        hidden_dt = datetime.strptime(hidden, "%Y-%m-%d %H:%M")
                        col_main_data["deadLineDateTime"] = (
                            hidden_dt + timedelta(days=1)
                        ).strftime("%Y-%m-%d %H:%M")
                    except Exception:
                        pass
            col_main_data["canPreDealMerge"] = None

        map_data = {
            "workflow_definition": workflow_def,
            "assDocDomain": collab_info.get("assDocDomain", []),
            "attFileDomain": collab_info.get("attFileDomain", []),
            "colMainData": col_main_data,
            "comment_deal": comment_deal,
        }

        # 与 Java line 327 一致
        form_data = "CSRFTOKEN=&_json_params=" + urllib.parse.quote_plus(
            json.dumps(map_data, ensure_ascii=False, separators=(",", ":")), safe=""
        )

        cur_template_id = col_main_data.get("curTemId", "")
        url = f"{self.a8_url}/seeyon/collaboration/collaboration.do?method={method}"
        referer = (
            f"{self.a8_url}/seeyon/collaboration/collaboration.do?"
            f"method=newColl&templateId={cur_template_id}&from=templateNewColl"
        )

        print(f"  method: {method}")
        print(f"  Referer: {referer}")
        print(f"  colMainData 完整数据: {json.dumps(col_main_data, ensure_ascii=False)}")
        print(f"  contentSaveId: {col_main_data.get('contentSaveId')}")
        print(f"  contentDataId: {col_main_data.get('contentDataId')}")
        print(f"  _json_params: {json.dumps(map_data, ensure_ascii=False)}")

        headers = {
            "Referer": referer,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "en,zh-CN;q=0.9,zh;q=0.8",
            "Cache-Control": "max-age=0",
            "Upgrade-Insecure-Requests": "1",
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": self.a8_url,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
            "Cookie": cookie,
        }
        response = None
        for i in range(3):
            response = self._request(
                "POST",
                url,
                cookie,
                data=form_data,
                headers=headers,
            )
            if method != "saveDraft":
                break
            if "content is null" not in (response.text or ""):
                break
            time.sleep(0.8 * (i + 1))

        print(f"  响应: status={response.status_code}, text_length={len(response.text)}")
        print(f"  返回内容: {response.text[:500] if response.text else '(空)'}")

        # 检查是否包含错误信息（JavaScript alert）
        if "alert" in response.text:
            # 提取 alert 里的错误信息
            alert_match = re.search(r"alert\(['\"]([^'\"]+)['\"]\)", response.text)
            if alert_match:
                error_msg = alert_match.group(1)
                print(f"  检测到错误: {error_msg}")
                raise Exception(f"表单提交失败，原因：{error_msg}")

        # 与 Java line 333-338 一致：body text 非空即报错
        soup = BeautifulSoup(response.text, "html.parser")
        body = soup.select_one("body")
        body_text = body.get_text(strip=True) if body else ""
        if method == "saveDraft" and "content is null" in body_text:
            template_payload = self._load_savedraft_template_payload()
            if template_payload:
                fallback_map_data = self._build_savedraft_payload_from_template(
                    template_payload=template_payload,
                    collab_info=collab_info,
                    save_entity=save_entity,
                    save_result=save_result,
                    dead_line_date_time=col_main_data.get("deadLineDateTime", ""),
                )
                fallback_form_data = "CSRFTOKEN=&_json_params=" + urllib.parse.quote_plus(
                    json.dumps(fallback_map_data, ensure_ascii=False, separators=(",", ":")),
                    safe="",
                )
                response = self._request(
                    "POST",
                    url,
                    cookie,
                    data=fallback_form_data,
                    headers=headers,
                )
                soup = BeautifulSoup(response.text, "html.parser")
                body = soup.select_one("body")
                body_text = body.get_text(strip=True) if body else ""
                print(f"  fallback 响应: status={response.status_code}, text_length={len(response.text)}")
                print(f"  fallback 返回内容: {response.text[:500] if response.text else '(空)'}")
        if body_text:
            print(f"DEBUG submitFormData error body: {body_text[:500]}")
            raise Exception(f"表单提交失败，原因：{body_text}")

        submit_meta: Dict[str, Any] = {}
        script_match = re.search(
            r"endSaveDraft\('([^']*)','([^']*)','([^']*)','([^']*)'\)",
            response.text or "",
        )
        if script_match:
            submit_meta = {
                "summary_id": script_match.group(1),
                "content_save_id": script_match.group(2),
                "content_data_id": script_match.group(3),
                "subject": script_match.group(4),
            }
        print("DEBUG submitFormData success!")
        return submit_meta

    def _add_formson_row(
        self,
        collab_info: Dict,
        save_entity: Dict,
        views: Dict,
        cookie: str,
    ) -> str:
        """新增子表行（与 Java addFormsonRow 一致）"""
        url = f"{self.a8_url}/seeyon/rest/cap4/form/addOrDelDataSubBean"

        form_app_id = collab_info.get("form_app_id", "")
        content_data_id = save_entity["content"].get("contentDataId", "")
        formson_items = save_entity.get("formson_0472", [])

        map_data = {
            "formId": form_app_id,
            "formMasterId": content_data_id,
            "preRecordId": formson_items[-1]["id"] if formson_items else "",
            "rightId": views.get("rightId", ""),
            "recordIds": [""],
            "tableName": "formson_0472",
            "type": "add",
            "mergeData": save_entity,
        }

        response = self._request("POST", url, cookie, json=map_data)
        result = response.json()
        success = result.get("data", {}).get("success", 0)

        if success != 1:
            raise Exception(f"添加行失败：{response.text}")

        table_data = result.get("data", {}).get("data", {}).get("tableData", {})
        add_items = table_data.get("formson_0472", {}).get("add", [])
        if add_items:
            return add_items[0].get("recordId", "")

        raise Exception("添加行失败：未获取到新行 ID")

    def _delete_formson_row(
        self,
        collab_info: Dict,
        save_entity: Dict,
        views: Dict,
        delete_record_id: str,
        cookie: str,
    ):
        """删除子表行（与 Java deleteFormsonRow 一致）"""
        url = f"{self.a8_url}/seeyon/rest/cap4/form/addOrDelDataSubBean"

        form_app_id = collab_info.get("form_app_id", "")
        content_data_id = save_entity["content"].get("contentDataId", "")

        map_data = {
            "formId": form_app_id,
            "formMasterId": content_data_id,
            "preRecordId": delete_record_id,
            "rightId": views.get("rightId", ""),
            "recordIds": [delete_record_id],
            "tableName": "formson_0472",
            "type": "delete",
            "mergeData": save_entity,
        }

        response = self._request("POST", url, cookie, json=map_data)
        result = response.json()
        success = result.get("data", {}).get("success", 0)

        if success != 1:
            raise Exception(f"删除行失败：{response.text}")

    def _bind_job_relation_data(
        self,
        save_entity: Dict,
        views: Dict,
        row_data_id: str,
        job_relation_ship_id: str,
        cookie: str,
    ):
        """绑定任务关系数据（与 Java bindJobRelationDataForNewRow 一致）"""
        content_data_id = save_entity["content"].get("contentDataId", "")
        content_template_id = save_entity["content"].get("contentTemplateId", "")

        # 获取关联数据（与 Java line 566-589 一致：POST + JSON body）
        get_url = f"{self.a8_url}/seeyon/rest/cap4/form/getFormRelationDatas"
        get_data = {
            "conditions": [],
            "fromDataId": content_data_id,
            "fromRecordId": row_data_id,
            "fromRelationAttr": "field0012",
            "isInit": "1",
            "isMainSelecter": "0",
            "page": 1,
            "relationShipId": job_relation_ship_id,
            "selectedMasterDataId": "",
            "templateId": content_template_id,
            "mergeData": save_entity,
        }

        response = self._request("POST", get_url, cookie, json=get_data)
        result = response.json()
        result_code = result.get("data", {}).get("code", "")

        if result_code != "2000":
            raise Exception(f"获取关联数据失败：{response.text}")

        relation_datas = result.get("data", {}).get("data", [])
        if not relation_datas:
            raise Exception(
                "工时条目关联数据详情未找到，请检查个人参与/负责任务是否正常，如无法选择任务请联系A8系统管理员处理后重试！"
            )

        # 执行绑定（与 Java line 592-609 一致）
        bind_url = f"{self.a8_url}/seeyon/rest/cap4/form/dealSelectedRelationData"
        bind_data = {
            "fromDataId": content_data_id,
            "fromRecordId": row_data_id,
            "formRightId": views.get("rightId", ""),
            "mergeData": save_entity,
            "relationShipId": job_relation_ship_id,
            "selectDatas": relation_datas,
            "selectRecordIds": {"formson_0472": row_data_id},
        }

        bind_response = self._request("POST", bind_url, cookie, json=bind_data)
        bind_result = bind_response.json()
        bind_success = bind_result.get("data", {}).get("success", 0)

        if bind_success != 1:
            raise Exception(f"绑定数据失败：{bind_response.text}")


# ============== A8 配置读写工具 ==============


async def load_a8_config() -> Optional[A8Config]:
    """从 settings 表加载 A8 配置"""
    from app.models.database import get_db

    async for db in get_db():
        db.row_factory = __import__("aiosqlite").Row
        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", ("a8_config",)
        )
        row = await cursor.fetchone()
        if row:
            return A8Config(**json.loads(row["value"]))
        return None


async def save_a8_config(config: A8Config):
    """保存 A8 配置到 settings 表"""
    from app.models.database import get_db

    async for db in get_db():
        config_dict = config.model_dump()
        await db.execute(
            """
            INSERT INTO settings (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET
                value = excluded.value,
                updated_at = CURRENT_TIMESTAMP
            """,
            ("a8_config", json.dumps(config_dict)),
        )
        await db.commit()
