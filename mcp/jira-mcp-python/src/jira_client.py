import os
import requests
from bs4 import BeautifulSoup
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class JiraClient:
    def __init__(
        self,
        url: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ):
        self.url = (url or os.getenv("JIRA_URL", "")).rstrip("/")
        self.username = username or os.getenv("JIRA_USERNAME")
        self.password = password or os.getenv("JIRA_PASSWORD")
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "Mozilla/5.0"})
        self.session.headers.update({"Accept-Encoding": "identity"})
        # 连接超时 5 秒，读取超时 30 秒
        self.connect_timeout = 5
        self.read_timeout = 30
        self._logged_in = False

    def login(self) -> bool:
        """通过表单登录 Jira"""
        try:
            # 1. 获取登录页面
            login_page = self.session.get(
                f"{self.url}/", timeout=(self.connect_timeout, self.read_timeout)
            )
            soup = BeautifulSoup(login_page.text, "html.parser")

            # 2. 查找登录表单
            login_form = soup.find("form", {"id": "login-form"})
            if not login_form:
                return False

            action = login_form.get("action")
            if not action.startswith("http"):
                action = f"{self.url}{action}"

            # 3. 获取 CSRF token
            atl_token = soup.find("meta", {"name": "atlassian-token"})
            token_value = atl_token.get("content") if atl_token else ""

            # 4. 提交登录表单
            login_data = {
                "os_username": self.username,
                "os_password": self.password,
                "os_cookie": "true",
                "atl_token": token_value,
                "login": "登录",
            }

            response = self.session.post(
                action,
                data=login_data,
                timeout=(self.connect_timeout, self.read_timeout),
            )

            # 5. 验证登录是否成功（检查重定向或页面内容）
            if response.status_code == 302:
                self._logged_in = True
                return True

            if "Dashboard" in response.text or "仪表板" in response.text:
                self._logged_in = True
                return True

            # 检查是否有错误提示
            if "login-form" not in response.text:
                self._logged_in = True
                return True

            return False

        except Exception as e:
            print(f"Login error: {e}")
            return False

    def _ensure_login(self):
        """确保已登录，如果未登录则尝试登录"""
        if not self._logged_in:
            if not self.login():
                raise RuntimeError("Jira 登录失败，请检查配置")

    def get_projects(self) -> list[dict]:
        """获取项目列表"""
        try:
            self._ensure_login()
            response = self.session.get(
                f"{self.url}/rest/api/2/project",
                timeout=(self.connect_timeout, self.read_timeout),
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception:
            return []

    def get_issues(self, jql: str, max_results: int = 1000, start_at: int = 0) -> dict:
        """搜索 issues"""
        try:
            self._ensure_login()
            url = f"{self.url}/rest/api/2/search"
            params = {
                "jql": jql,
                "startAt": start_at,
                "maxResults": max_results,
                "fields": "*all",
            }

            response = self.session.get(
                url, params=params, timeout=(self.connect_timeout, self.read_timeout)
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "issues": data.get("issues", []),
                    "total": data.get("total", 0),
                    "startAt": data.get("startAt", 0),
                    "maxResults": data.get("maxResults", max_results),
                }
            return {
                "issues": [],
                "total": 0,
                "startAt": start_at,
                "maxResults": max_results,
            }
        except Exception:
            return {
                "issues": [],
                "total": 0,
                "startAt": start_at,
                "maxResults": max_results,
            }

    def get_transitions(self, issue_key: str) -> list[dict]:
        """获取 issue 可用的状态变更"""
        try:
            self._ensure_login()
            url = f"{self.url}/rest/api/2/issue/{issue_key}/transitions"
            response = self.session.get(
                url, timeout=(self.connect_timeout, self.read_timeout)
            )
            if response.status_code == 200:
                data = response.json()
                return [
                    {"id": t["id"], "name": t["name"]}
                    for t in data.get("transitions", [])
                ]
            return []
        except Exception:
            return []

    def do_transition(self, issue_key: str, transition_id: str) -> bool:
        """执行状态变更"""
        try:
            self._ensure_login()
            url = f"{self.url}/rest/api/2/issue/{issue_key}/transitions"
            payload = {"transition": {"id": transition_id}}
            response = self.session.post(
                url, json=payload, timeout=(self.connect_timeout, self.read_timeout)
            )
            return response.status_code in (200, 204)
        except Exception:
            return False
