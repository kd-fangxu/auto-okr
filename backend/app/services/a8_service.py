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
    def _get_crypto_js(cls) -> str:
        """获取 crypto.js 内容（类级别缓存）"""
        if cls._crypto_js is None:
            crypto_url = "http://pp.bosssoft.com.cn:28101/seeyon/common/js/crypto.js?V=V8_1SP2_230116_1705096"
            cls._crypto_js = requests.get(crypto_url).text
        return cls._crypto_js

    @classmethod
    def _get_v8_context(cls):
        """获取 MiniRacer V8 上下文（类级别缓存，和 Java V8 引擎行为一致）"""
        if cls._v8_context is None:
            from py_mini_racer import py_mini_racer

            crypto_js = cls._get_crypto_js()
            ctx = py_mini_racer.MiniRacer()
            ctx.eval(crypto_js)
            ctx.eval("""
function encryptPassword(oPwd, _SecuritySeed) {
    return CryptoJS.DES.encrypt(CryptoJS.enc.Utf8.parse(oPwd), _SecuritySeed).toString();
}
""")
            cls._v8_context = ctx
        return cls._v8_context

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
    def login_with_cache(cls, username: str, password: str) -> str:
        """
        带缓存的登录，避免频繁请求
        """
        cache_key = f"{username}"
        print(
            f"DEBUG login_with_cache: username={username}, cache_keys={list(cls._cache.keys())}"
        )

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
    ):
        self.a8_url = a8_url
        self.auto_ignore_push_warning = auto_ignore_push_warning
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
        )

        A8LoginUtils.set_a8_url(a8_url)
        A8TodoUtils.set_a8_url(a8_url)

    def _login(self, username: str, password: str) -> str:
        """登录并返回 Cookie"""
        cookie = A8LoginUtils.login_with_cache(username, password)
        return cookie

    def _request(
        self, method: str, url: str, cookie: str, **kwargs
    ) -> requests.Response:
        """发送 HTTP 请求"""
        headers = kwargs.pop("headers", {})
        headers["Cookie"] = cookie
        return self.session.request(method, url, headers=headers, **kwargs)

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
        """测试 A8 连接"""
        try:
            cookie = self._login(username, password)
            return cookie
        except Exception as e:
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
        使用 cap4 REST API 发送或暂存工时报告
        与 Java sendReport 方法完全一致

        优先使用 browser_cookie（用户提供的浏览器cookie），如果为空则尝试登录
        """
        # 参数校验
        if not username:
            raise Exception("A8系统用户名不能为空")
        if not template_id:
            raise Exception("A8系统工时模板ID不能为空")
        if not password:
            raise Exception("A8系统密码不能为空")

        # 优先使用用户提供的浏览器cookie，绕过脚本登录限制
        if browser_cookie:
            cookie = browser_cookie
            print("DEBUG: 使用用户提供的浏览器cookie")
        else:
            cookie = self._login(username, password)

        # 1. 获取 CollaborationInfo（与 Java line 144 一致）
        collab_info = self._get_collaboration_info(template_id, cookie)

        # 2. 获取初始表单数据 (createOrEdit)
        create_res = self._get_cap4_create_data(template_id, cookie)
        if not create_res:
            raise Exception("获取 cap4 表单数据失败")

        # 3. 构建保存实体
        save_entity = self._build_cap4_save_entity(
            create_res,
            template_id,
            category_map,
            report_detail_list,
            report_summary,
            save_as_draft,
            collab_info,
        )

        # 4. 保存表单数据
        save_result = self._save_cap4_form(save_entity, cookie)

        # 5. 提交表单数据（与 Java line 159 submitFormData 一致）
        self._submit_form_data(collab_info, save_entity, save_result, cookie)

        # 从 save_result.content 中获取 id（id 在 content 对象内部）
        content_id = None
        if isinstance(save_result, dict):
            content_obj = save_result.get("content", {})
            if isinstance(content_obj, dict):
                content_id = content_obj.get("id")

        return {
            "success": True,
            "message": "工时报告提交成功",
            "data": {
                "content_id": content_id,
                "content_data_id": save_result.get("contentDataId"),
            },
        }

    def _get_cap4_create_data(self, template_id: str, cookie: str) -> Optional[Dict]:
        """获取 cap4 表单初始数据（right_id 从 views[0] 动态获取，不再使用实例属性）"""
        url = f"{self.a8_url}/seeyon/rest/cap4/form/createOrEdit"
        params = {
            "_r": "v",
            "type": "create",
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
        headers = {
            "Content-Type": "application/json",
            "Referer": f"{self.a8_url}/seeyon/common/cap4/template/display/pc/form/dist/index.html?_r=v&type=create&moduleId={template_id}&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1",
        }
        response = self._request("POST", url, cookie, json=params, headers=headers)
        if response.status_code != 200:
            return None
        try:
            res_json = response.json()
            # 外层code为0表示成功，内层data.code为"200"表示业务成功
            if res_json.get("code") == 0 or res_json.get("code") == "0":
                inner_data = res_json.get("data", {})
                if isinstance(inner_data, dict) and inner_data.get("code") == "200":
                    return inner_data.get("data", {})
                elif isinstance(inner_data, dict):
                    return inner_data
                return inner_data
        except Exception:
            pass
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
        # 如果获取失败则使用空字符串，后续请求会使用正确的值
        content_right_id = ""
        if views_list and isinstance(views_list, list) and len(views_list) > 0:
            content_right_id = views_list[0].get("rightId", "")

        # 生成 requestId
        request_id = str(uuid.uuid4()).replace("-", "")

        # 获取 content.id 和 contentDataId（它们是两个不同的字段）
        content_id = content_data.get("id", "")
        content_data_id = content_data.get("contentDataId", "")
        # 使用 collab_info 中的 summary_id（与 Java line 719 一致，不区分 saveType）
        module_id = collab_info.get("summary_id", "") if collab_info else ""

        # 构建 content
        content = {
            "moduleTemplateId": template_id,
            "contentTemplateId": content_data.get("contentTemplateId", ""),
            "contentType": content_data.get("contentType", "20"),
            "moduleId": module_id,  # 使用实际的 moduleId
            "title": f"工时报告-{datetime.now().strftime('%Y-%m-%d')}",
            "rightId": content_right_id,  # 从 views[0] 动态获取
            "viewId": view_info.get("viewId", "2347691809210188539"),
            "moduleType": "1",
            "isMerge": content_data.get("isMerge", "1"),
            # 保存为草稿时，不检查规则（与 Java line 701 一致）
            "needCheckRule": "0" if save_as_draft else "1",
            "needDataUnique": "1",
            "needAutoCollect": "1",
            "needSn": content_data.get("needSn", "0"),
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

        url = f"{self.a8_url}/seeyon/rest/cap4/form/saveOrUpdate"
        headers = {
            "Content-Type": "application/json;charset=UTF-8",
            "Referer": f"{self.a8_url}/seeyon/common/cap4/template/display/pc/form/dist/index.html?_r=v&type=create&rightId={right_id}&moduleId={template_id}&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1",
            "Origin": self.a8_url,
        }

        response = self._request("POST", url, cookie, json=save_entity, headers=headers)

        if response.status_code != 200:
            raise Exception(f"保存表单数据失败: HTTP {response.status_code}")

        result = response.json()
        print(f"DEBUG save_cap4_form response: {result}")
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
        from_type = (
            "bizconfig" if template_id == A8_SYSTEM_TEMPLATE_ID else "templateNewColl"
        )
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
        content["title"] = "工时报告-{项目名称}-{报告内容}-{填报人}-{填报日期}"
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

        url = f"{self.a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager&rnd={abs(int.from_bytes(secrets.token_bytes(4), 'big', signed=True))}"
        arguments = json.dumps([collab_info.get("summary_id", ""), "false"])
        data = f"managerMethod=checkAffairAndLock4NewColJson&arguments={urllib.parse.quote(arguments)}"

        response = self._request(
            "POST",
            url,
            cookie,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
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

    def _submit_form_data(
        self,
        collab_info: Dict,
        save_entity: Dict,
        save_result: Dict,
        cookie: str,
    ):
        """提交表单数据（与 Java submitFormData 一致）"""
        workflow_def = collab_info.get("workflow_definition", {}).copy()
        col_main_data = collab_info.get("colMainData", {}).copy()
        comment_deal = collab_info.get("comment_deal", {}).copy()

        content = save_entity["content"]
        summary_id = collab_info.get("summary_id", "")

        # 替换关键数据（与 Java line 264-274 一致）
        comment_deal["moduleId"] = summary_id
        comment_deal["content_coll"] = ""

        # 注意：save_result 是 _save_or_update 返回的 content 对象（已经提取了嵌套的 content）
        # save_result 顶层就有 id，不需要再从 save_result.content 中获取
        col_main_data["formRecordid"] = content.get("contentDataId", "")
        col_main_data["contentSaveId"] = save_result.get("id", "")
        col_main_data["contentDataId"] = content.get("contentDataId", "")
        col_main_data["contentTemplateId"] = content.get("contentTemplateId", "")
        col_main_data["contentRightId"] = content.get("rightId", "")
        col_main_data["contentZWID"] = save_result.get("id", "")

        # 与 Java line 273 一致：设置 deadLineDateTime 为下周周一
        from datetime import timedelta

        now = datetime.now()
        days_until_monday = (7 - now.weekday()) % 7
        if days_until_monday == 0:
            days_until_monday = 7
        next_monday = now.date() + timedelta(days=days_until_monday)
        col_main_data["deadLineDateTime"] = next_monday.strftime("%Y-%m-%d 00:00")

        col_main_data["bodyType"] = collab_info.get("body_type", "")

        # 流程默认值（与 Java line 277-308 一致）
        col_main_data["processTermType"] = "0"
        col_main_data["processTermType_select"] = "0"
        col_main_data["processTermType_text"] = "自动终止"
        col_main_data["processTermTypeCheck"] = None

        col_main_data["importantLevel"] = "1"
        col_main_data["importantLevel_select"] = "1"
        col_main_data["importantLevel_text"] = "普通"

        col_main_data["deadlineTemplate"] = "2880"
        col_main_data["deadlineTemplate_select"] = "2880"
        col_main_data["deadlineTemplate_text"] = "2天"

        col_main_data["colPigeonhole"] = "1"
        col_main_data["colPigeonhole_select"] = "1"
        col_main_data["colPigeonhole_text"] = "无"

        col_main_data["advanceRemind"] = "0"
        col_main_data["advanceRemind_select"] = "0"
        col_main_data["advanceRemind_text"] = "无"

        col_main_data["remindInterval"] = "2880"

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
        save_type = content.get("SaveType", "1")
        opt_type = content.get("OptType", "")
        save_as_draft = save_type == "5" and opt_type == "saveAs"

        method = "send"
        if save_as_draft:
            method = "saveDraft"
            col_main_data["saveAsFlag"] = "saveAsDraft"

        # 流程信息补充（与 Java line 320-324 一致）
        if save_as_draft:
            workflow_def["toReGo"] = ""
            workflow_def["workflow_last_input"] = ""
            workflow_def["workflow_node_condition_input"] = ""

        map_data = {
            "workflow_definition": workflow_def,
            "assDocDomain": collab_info.get("assDocDomain", []),
            "attFileDomain": collab_info.get("attFileDomain", []),
            "colMainData": col_main_data,
            "comment_deal": comment_deal,
        }

        # 与 Java line 327 一致
        form_data = "CSRFTOKEN=&_json_params=" + urllib.parse.quote(
            json.dumps(map_data, ensure_ascii=False)
        )

        cur_template_id = col_main_data.get("curTemId", "")
        url = f"{self.a8_url}/seeyon/collaboration/collaboration.do?method={method}"
        referer = (
            f"{self.a8_url}/seeyon/collaboration/collaboration.do?"
            f"method=newColl&templateId={cur_template_id}&from=templateNewColl"
        )

        response = self._request(
            "POST", url, cookie, data=form_data, headers={"Referer": referer}
        )

        # 与 Java line 333-338 一致：body text 非空即报错
        soup = BeautifulSoup(response.text, "html.parser")
        body = soup.select_one("body")
        if body is not None and body.get_text(strip=True):
            error_text = body.get_text(strip=True)
            raise Exception(f"表单提交失败，原因：{error_text}")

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
