"""
A8 工时系统 Python 客户端
将 A8Client.java 翻译为 Python 实现
"""

import json
import re
import time
import logging
from datetime import datetime, date
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import urllib.parse

import requests
from bs4 import BeautifulSoup
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# A8 系统常量
A8_URL = "http://120.35.0.67:28101"
A8_SYSTEM_TEMPLATE_ID = "6207023474915167786"
A8_RIGHT_ID = "2347691809210188539.-1900397636481823472_2471550285259033538.8156955229971566454"
A8_HOURS_OF_DAY = 8
DEFAULT_JOB_TYPE_NAME = "开发"

# Cookie 缓存文件
COOKIE_CACHE_FILE = Path(__file__).parent.parent.parent / "data" / "a8_cookie_cache.json"


class A8Config(BaseModel):
    url: str = A8_URL
    username: str = ""
    password: str = ""
    template_id: str = A8_SYSTEM_TEMPLATE_ID
    auto_approve: bool = False
    auto_ignore_push_warning: bool = False


# ============== A8LoginUtils - 登录工具类 ==============


class A8LoginUtils:
    """A8 登录工具类，支持 Cookie 缓存"""

    _cache: Dict[str, Any] = {}

    @classmethod
    def set_a8_url(cls, url: str):
        cls._cache["a8_url"] = url

    @classmethod
    def login(cls, username: str, password: str) -> str:
        """
        单次登录，返回 Cookie
        """
        a8_url = cls._cache.get("a8_url", A8_URL)

        # 访问登录页面获取 session
        session = requests.Session()
        session.get(f"{a8_url}/seeyon/main.do")

        # 提交登录
        login_data = {
            "loginName": username,
            "password": password,
            "csrfToken": "",
            "lt": "",
            "rememberName": "true",
        }

        response = session.post(
            f"{a8_url}/seeyon/main.do?method=login",
            data=login_data,
            allow_redirects=False,
        )

        # 从响应头获取 Set-Cookie
        cookies = session.cookies.get_dict()
        cookie_str = "; ".join([f"{k}={v}" for k, v in cookies.items()])

        if not cookie_str:
            # 尝试从 HTML 中提取 session 信息
            raise Exception("A8 登录失败：未获取到有效 Cookie")

        return cookie_str

    @classmethod
    def login_with_cache(cls, username: str, password: str) -> str:
        """
        带缓存的登录，避免频繁请求
        """
        cache_key = f"{username}"

        # 检查缓存是否有效（1小时过期）
        if cache_key in cls._cache:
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
            headers = {"Cookie": cookie}
            response = requests.get(
                f"{a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager&rnd=1",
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
                if "工时" in item.get("subject", "") or "工时" in item.get("description", "")
            ]
        except Exception:
            return []

    @classmethod
    def batch_approval(cls, todo_list: List[Dict], cookie: str):
        """批量审批待办"""
        url = f"{cls._a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=pendingAffairExt&rnd=1"
        headers = {"Cookie": cookie, "Content-Type": "application/x-www-form-urlencoded"}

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

        report_detail_list: 工时明细列表，每项包含:
            - activity_date: 日期
            - work_category: 工作分类
            - problem_category: 问题类别
            - cost_time: 耗时
            - work_content: 工作内容
            - remark: 备注
            - jira_job_code: Jira Issue Code (可选)
        """
        cookie = self._login(username, password)

        # 1. 获取 CollaborationInfo
        collab_info = self._get_collaboration_info(template_id, cookie)

        # 2. 获取模板创建详情
        create_res = self._get_create_detail_by_template_id(template_id, cookie)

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
        """获取协同信息"""
        from_type = "templateNewColl"
        url = f"{self.a8_url}/seeyon/collaboration/collaboration.do?method=newColl&from={from_type}&templateId={template_id}"
        response = self._request("GET", url, cookie)
        html = response.text

        collab_info = {}

        # 解析关键变量
        patterns = {
            "summary_id": r"var\s+summaryId\s*=\s*\"([0-9-]+)\"",
            "form_record_id": r"var\s+formRecordid\s*=\s*\"([0-9-]+)\"",
            "form_app_id": r"var\s+formAppid\s*=\s*'([0-9-]+)'",
            "match_request_token": r"var\s+matchRequestToken\s*=\s*'([^']+)'",
            "body_type": r"var\s+bodyType\s*=\s*'([^']+)'",
        }

        for key, pattern in patterns.items():
            matcher = re.search(pattern, html)
            if matcher:
                collab_info[key] = matcher.group(1)

        soup = BeautifulSoup(html, "html.parser")

        # 解析 workflow_definition
        workflow_def_el = soup.select_one("#workflow_definition")
        if workflow_def_el:
            workflow_def = {}
            for inp in workflow_def_el.select("input"):
                id_val = inp.get("id")
                value = inp.get("value", "")
                if id_val:
                    workflow_def[id_val] = value
            workflow_def["workflow_node_condition_input"] = json.dumps(
                {"matchRequestToken": collab_info.get("match_request_token", "")}
            )
            collab_info["workflow_definition"] = workflow_def

        # 解析 colMainData
        col_main_el = soup.select_one("#colMainData")
        if col_main_el:
            col_main_data = {}
            for inp in col_main_el.select("input"):
                id_val = inp.get("id")
                value = inp.get("value", "")
                if id_val:
                    col_main_data[id_val] = value
            collab_info["colMainData"] = col_main_data

        # 解析 comment_deal
        comment_deal_el = soup.select_one("#comment_deal")
        if comment_deal_el:
            comment_deal = {}
            for inp in comment_deal_el.select("input"):
                id_val = inp.get("id")
                value = inp.get("value", "")
                if id_val:
                    comment_deal[id_val] = value
            collab_info["comment_deal"] = comment_deal

        # 空值字段设为 false
        for key in ["toReGo", "workflow_last_input"]:
            if key not in collab_info.get("workflow_definition", {}):
                collab_info["workflow_definition"][key] = "false"

        # 空域
        collab_info["attFileDomain"] = []
        collab_info["assDocDomain"] = []

        return collab_info

    def _get_create_detail_by_template_id(
        self, template_id: str, cookie: str
    ) -> Dict:
        """获取模板创建详情"""
        url = f"{self.a8_url}/seeyon/rest/cap4/form/createOrEdit"

        params = {
            "_r": "v",
            "type": "create",
            "rightId": A8_RIGHT_ID,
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

        response = self._request("GET", url, cookie, params=params)
        return response.json()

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
        """构建保存实体"""

        data_detail = create_res.get("data", {}).get("data", {})
        table_info = data_detail.get("tableInfo", {})
        view_info = data_detail.get("viewInfo", {})

        # 找到当前视图
        current_view_id = view_info.get("viewId")
        views = data_detail.get("views", [])
        current_view = next(
            (v for v in views if v.get("viewId") == current_view_id), views[0]
        )

        # 构建 content
        res_content = data_detail.get("content", {})
        content = {
            "isMerge": "1",
            "NeedCheckRule": "0" if save_as_draft else ("0" if confirmed else "1"),
            "NeedSn": "0",
            "NeedCheckCustom": "1",
            "title": "工时报告-{项目名称}-{报告内容}-{填报人}-{填报日期}",
            "SaveType": "5" if save_as_draft else "1",
            "OptType": "saveAs" if save_as_draft else None,
            "checkNull": "0" if save_as_draft else "1",
            "moduleTemplateId": template_id,
            "moduleId": collab_info.get("summary_id", ""),
        }
        if save_as_draft:
            content["OptType"] = "saveAs"
        elif confirmed:
            content["NeedCheckRule"] = "0"

        # 主表字段
        res_field_info = table_info.get("formmain", {}).get("fieldInfo", {})
        formmain = {
            "field0039": res_field_info.get("field0039", {}).get("value", ""),  # 表单标题
            "field0002": res_field_info.get("field0002", {}).get("value", ""),  # 填报人
            "field0001": datetime.now().strftime("%Y-%m-%d"),  # 填报日期
            "field0085": res_field_info.get("field0085", {}).get("value", ""),  # 填报人工号
            "field0019": "",  # 单据编号
            "field0087": res_field_info.get("field0087", {}).get("value", ""),  # 填报人部门
            "field0052": "",  # 填写提示
            "field0158": res_field_info.get("field0158", {}).get("value", ""),  # 是否项目工时
            "field0020": res_field_info.get("field0020", {}).get("value", ""),  # 项目编号
            "field0003": res_field_info.get("field0003", {}).get("value", ""),  # 项目名称
            "field0075": res_field_info.get("field0075", {}).get("value", ""),  # 项目隶属部门
            "field0044": res_field_info.get("field0044", {}).get("value", ""),  # 项目状态
            "field0079": res_field_info.get("field0079", {}).get("value", ""),  # 项目经理
            "field0081": res_field_info.get("field0081", {}).get("value", ""),  # 项目类型
            "field0130": res_field_info.get("field0130", {}).get("value", ""),  # 项目总监
            "field0102": res_field_info.get("field0102", {}).get("value", ""),  # 项目角色
            "field0028": res_field_info.get("field0028", {}).get("value", ""),  # 总工时
            "field0004": report_summary,  # 工时标题
            "field0106": res_field_info.get("field0106", {}).get("value", ""),  # 提示
        }

        # 聚合工时明细
        merged_items = self._merge_report_detail(
            report_detail_list, category_map
        )

        # 构建子表数据
        formson_list = []
        res_formson = next(
            (
                fs
                for fs in table_info.get("formson", [])
                if fs.get("tableName") == "formson_0472"
            ),
            None,
        )

        if not res_formson:
            raise Exception("未找到工时子表 formson_0472")

        res_items = res_formson.get("pageData", {}).get("items", [])
        if not res_items:
            raise Exception("模板工时条目为空")

        # 获取任务类型映射
        first_item_fields = res_items[0].get("field0134", {})
        job_type_enums = first_item_fields.get("enums", [])
        job_type_name_id_map = {
            e.get("showValue", ""): e.get("id", "") for e in job_type_enums
        }

        # 获取关联任务 ID
        first_item_field0012 = res_items[0].get("field0012", {})
        relation_data_str = first_item_field0012.get("relationData", "")
        job_relation_ship_id = None
        if relation_data_str:
            try:
                rel_data = json.loads(relation_data_str)
                job_relation_ship_id = rel_data.get("relationShipId")
            except Exception:
                pass

        if not job_relation_ship_id:
            raise Exception("未获取到工时条目任务关联关系 ID")

        # 计算每天总工时
        day_cost_map: Dict[str, float] = {}
        for item in merged_items:
            day_key = item["activity_date"]
            day_cost_map[day_key] = day_cost_map.get(day_key, 0) + float(
                item["cost_time"]
            )

        total_cost = sum(day_cost_map.values())

        # 子表页信息
        page_info = {
            "formson_0472": {
                "page": 1,
                "size": 20,
                "filterFields": [],
                "sortFields": [],
            }
        }

        # 模板条目作为基础
        item_template = res_items[0]

        # 计算需要的行数
        need_rows = len(merged_items)
        template_rows = len(res_items)

        # 构建子表行
        formson_items = []
        for i, item in enumerate(merged_items):
            # 使用模板创建的行或新增行
            if i < template_rows:
                template_row = res_items[i]
                record_id = template_row.get("recordId", "")
                group_sort = template_row.get("groupSort", "")
            else:
                # 需要新增行
                record_id = self._add_formson_row(
                    collab_info, template_id, current_view, formson_items[-1] if formson_items else None, cookie
                )
                group_sort = str(i)
                # 绑定任务关系
                self._bind_job_relation_data(
                    collab_info, template_id, current_view, record_id, job_relation_ship_id, cookie
                )

            # 计算当日已投入工时
            day_cost = day_cost_map.get(item["activity_date"], 0)

            # 获取任务类型 ID
            job_type_id = job_type_name_id_map.get(DEFAULT_JOB_TYPE_NAME)
            if item.get("job_type"):
                job_type_id = job_type_name_id_map.get(
                    item["job_type"], job_type_id
                )

            formson_items.append({
                "id": record_id,
                "groupSort": group_sort,
                "field0010": template_row.get("field0010", {}).get("value", ""),  # 序号
                "field0134": job_type_id,  # 任务类型
                "field0012": template_row.get("field0012", {}).get("value", ""),  # 任务名称
                "field0168": template_row.get("field0168", {}).get("showValue", ""),  # 计划完成日期
                "field0160": template_row.get("field0160", {}).get("value", ""),  # 任务完成比
                "field0166": template_row.get("field0166", {}).get("value", ""),  # 实际任务工时
                "field0049": item["activity_date"],  # 工时日期
                "field0127": str(day_cost),  # 当日已投入工时
                "field0053": str(item["cost_time"]),  # 本次投入工时
                "field0152": str(round(float(item["cost_time"]) / A8_HOURS_OF_DAY, 2)),  # 投入人天
                "field0064": item["description"],  # 工时描述
                "field0027": item.get("result", ""),  # 成果
            })

        # 更新主表
        formmain["field0028"] = str(total_cost)  # 合计工时

        save_entity = {
            "content": content,
            "formmain_0471": formmain,
            "formson_0472": formson_items,
            "pageInfo": page_info,
            "attachments": [],
        }

        return save_entity

    def _merge_report_detail(
        self, report_detail_list: List[Dict], category_map: Dict[str, str]
    ) -> List[Dict]:
        """
        按日期和任务类型聚合工时明细
        """
        from collections import defaultdict

        merged: Dict[str, Dict] = {}

        for item in report_detail_list:
            date_key = item.get("activity_date", "")
            # 获取任务类型
            work_cat = item.get("work_category", "")
            problem_cat = item.get("problem_category", "")
            map_key = f"{work_cat}-{problem_cat}"
            job_type = category_map.get(map_key, DEFAULT_JOB_TYPE_NAME)

            group_key = f"{date_key}|{job_type}"

            if group_key not in merged:
                merged[group_key] = {
                    "activity_date": date_key,
                    "job_type": job_type,
                    "cost_time": 0.0,
                    "description": "",
                    "result": "",
                    "items": [],
                }

            cost = float(item.get("cost_time", 0))
            merged[group_key]["cost_time"] += cost
            merged[group_key]["items"].append(item)

            # 构建描述（合并多条）
            jira_code = item.get("jira_job_code", "")
            work_content = item.get("work_content", "")
            remark = item.get("remark", "")

            desc_parts = []
            if jira_code:
                desc_parts.append(f"[{jira_code}]")
            desc_parts.append(work_content)
            if remark:
                desc_parts.append(f"\n{ remark}")

            existing_desc = merged[group_key]["description"]
            if existing_desc:
                merged[group_key]["description"] += f"\n\n{'; '.join(desc_parts)}"
            else:
                merged[group_key]["description"] = "; ".join(desc_parts)

        # 按日期排序
        result = sorted(merged.values(), key=lambda x: x["activity_date"])
        return result

    def _check_affair_and_lock(self, collab_info: Dict, cookie: str):
        """检查事务并加锁"""
        url = f"{self.a8_url}/seeyon/ajax.do?method=ajaxAction&managerName=colManager&rnd=1"
        arguments = json.dumps([collab_info.get("summary_id", ""), "false"])
        data = f"managerMethod=checkAffairAndLock4NewColJson&arguments={urllib.parse.quote(arguments)}"

        response = self._request(
            "POST", url, cookie, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        return response

    def _save_or_update(self, save_entity: Dict, cookie: str) -> Dict:
        """保存或更新表单数据"""
        template_id = save_entity["content"].get("moduleTemplateId", "")
        right_id = A8_RIGHT_ID
        module_template_id = save_entity["content"].get("moduleTemplateId", "")

        referer = (
            f"{self.a8_url}/seeyon/common/cap4/template/display/pc/form/dist/index.html"
            f"?_r=v&type=create&rightId={right_id}&moduleId={module_template_id}"
            f"&subState=&isSubFlow=false&moduleType=1&sourceType=&sourceId=&nocache=1"
        )

        url = f"{self.a8_url}/seeyon/rest/cap4/form/saveOrUpdate"

        response = self._request(
            "POST", url, cookie, json=save_entity, headers={"Referer": referer}
        )

        result = response.json()
        data = result.get("data", {}).get("data", {})
        success = result.get("data", {}).get("success", 0)

        if success != 1:
            code = result.get("data", {}).get("code", "")
            message = result.get("data", {}).get("message", "保存失败")

            # 3003 为需要确认的校验规则
            if code == "3003":
                validate_result = data.get("validateResult", {})
                warn_msgs = validate_result.get("warnMsg", [])
                fail_msgs = validate_result.get("failMsg", [])
                err_text = "\n".join(
                    [m.get("tips", "") for m in warn_msgs + fail_msgs]
                )
                raise Exception(f"需要确认: {err_text}")

            raise Exception(f"保存表单数据失败: {message}")

        return data.get("content", {})

    def _submit_form_data(
        self,
        collab_info: Dict,
        save_entity: Dict,
        save_result: Dict,
        cookie: str,
    ):
        """提交表单数据"""
        workflow_def = collab_info.get("workflow_definition", {}).copy()
        col_main_data = collab_info.get("colMainData", {}).copy()
        comment_deal = collab_info.get("comment_deal", {}).copy()

        content = save_entity["content"]
        summary_id = collab_info.get("summary_id", "")

        # 补充提交数据
        comment_deal["moduleId"] = summary_id
        comment_deal["content_coll"] = ""

        col_main_data["formRecordid"] = content.get("contentDataId", "")
        col_main_data["contentSaveId"] = save_result.get("id", "")
        col_main_data["contentDataId"] = content.get("contentDataId", "")
        col_main_data["contentTemplateId"] = content.get("contentTemplateId", "")
        col_main_data["contentRightId"] = content.get("rightId", "")
        col_main_data["contentZWID"] = save_result.get("id", "")
        col_main_data["bodyType"] = collab_info.get("bodyType", "")

        # 流程默认值
        col_main_data["processTermType"] = "0"
        col_main_data["processTermType_select"] = "0"
        col_main_data["processTermType_text"] = "自动终止"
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

        # 提交流式
        save_type = content.get("SaveType", "1")
        method = "send" if save_type != "5" else "saveDraft"

        map_data = {
            "workflow_definition": workflow_def,
            "assDocDomain": collab_info.get("assDocDomain", []),
            "attFileDomain": collab_info.get("attFileDomain", []),
            "colMainData": col_main_data,
            "comment_deal": comment_deal,
        }

        if save_type == "5":
            workflow_def["toReGo"] = ""
            workflow_def["workflow_last_input"] = ""
            map_data["colMainData"]["saveAsFlag"] = "saveAsDraft"

        form_data = (
            "CSRFTOKEN=&_json_params="
            + urllib.parse.quote(json.dumps(map_data, ensure_ascii=False))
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

        # 检查错误
        soup = BeautifulSoup(response.text, "html.parser")
        body = soup.select_one("body")
        if body and body.text().strip():
            error_text = body.text().strip()
            if "error" in error_text.lower() or "失败" in error_text:
                raise Exception(f"表单提交失败: {error_text}")

    def _add_formson_row(
        self,
        collab_info: Dict,
        template_id: str,
        current_view: Dict,
        last_row: Optional[Dict],
        cookie: str,
    ) -> str:
        """新增子表行"""
        url = f"{self.a8_url}/seeyon/rest/cap4/form/addOrDelDataSubBean"

        form_app_id = collab_info.get("formAppId", "")
        content_data_id = ""

        map_data = {
            "formId": form_app_id,
            "formMasterId": content_data_id,
            "preRecordId": last_row.get("id", "") if last_row else "",
            "rightId": current_view.get("rightId", ""),
            "recordIds": [""],
            "tableName": "formson_0472",
            "type": "add",
        }

        response = self._request("POST", url, cookie, json=map_data)
        result = response.json()
        success = result.get("data", {}).get("success", 0)

        if success != 1:
            raise Exception(f"新增行失败: {result}")

        table_data = result.get("data", {}).get("data", {}).get("tableData", {})
        add_items = table_data.get("formson_0472", {}).get("add", [])
        if add_items:
            return add_items[0].get("recordId", "")

        raise Exception("新增行失败：未获取到新行 ID")

    def _bind_job_relation_data(
        self,
        collab_info: Dict,
        template_id: str,
        current_view: Dict,
        row_data_id: str,
        job_relation_ship_id: str,
        cookie: str,
    ):
        """绑定任务关系数据"""
        content_data_id = ""

        # 获取关联数据
        get_url = f"{self.a8_url}/seeyon/rest/cap4/form/getFormRelationDatas"
        get_params = {
            "conditions": [],
            "fromDataId": content_data_id,
            "fromRecordId": row_data_id,
            "fromRelationAttr": "field0012",
            "isInit": "1",
            "isMainSelecter": "0",
            "page": 1,
            "relationShipId": job_relation_ship_id,
            "selectedMasterDataId": "",
            "templateId": template_id,
        }

        response = self._request("GET", get_url, cookie, params=get_params)
        result = response.json()
        code = result.get("data", {}).get("code", "")

        if code != "2000":
            logger
            if code != "2000":
                logger.warning(f"获取关联数据失败: {result}")
                return

            relation_datas = result.get("data", {}).get("data", [])
            if not relation_datas:
                raise Exception("工时条目关联数据详情未找到，请检查任务关联配置")

            # 执行绑定
            bind_url = f"{self.a8_url}/seeyon/rest/cap4/form/dealSelectedRelationData"
            bind_data = {
                "fromDataId": content_data_id,
                "fromRecordId": row_data_id,
                "formRightId": current_view.get("rightId", ""),
                "relationShipId": job_relation_ship_id,
                "selectDatas": relation_datas,
                "selectRecordIds": {"formson_0472": row_data_id},
            }

            bind_response = self._request("POST", bind_url, cookie, json=bind_data)
            bind_result = bind_response.json()
            bind_success = bind_result.get("data", {}).get("success", 0)

            if bind_success != 1:
                raise Exception(f"绑定数据失败: {bind_result}")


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
