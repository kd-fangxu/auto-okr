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
        self.url = url or os.getenv("JIRA_URL")
        self.username = username or os.getenv("JIRA_USERNAME")
        self.password = password or os.getenv("JIRA_PASSWORD")
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "Mozilla/5.0"})
        self.session.headers.update({"Accept-Encoding": "identity"})
        self.timeout = 60

    def login(self) -> bool:
        try:
            login_page = self.session.get(f"{self.url}/", timeout=self.timeout)

            soup = BeautifulSoup(login_page.text, "html.parser")

            login_form = soup.find("form", {"id": "login-form"})
            if not login_form:
                return False

            action = login_form.get("action")
            if not action.startswith("http"):
                action = f"{self.url}{action}"

            atl_token = soup.find("meta", {"name": "atlassian-token"})
            token_value = atl_token.get("content") if atl_token else ""

            login_data = {
                "os_username": self.username,
                "os_password": self.password,
                "os_cookie": "true",
                "atl_token": token_value,
                "login": "登录",
            }

            response = self.session.post(action, data=login_data, timeout=self.timeout)

            return (
                "Dashboard" in response.text
                or "我的仪表板" in response.text
                or response.status_code == 302
            )

        except Exception:
            return False

    def get_projects(self) -> list[dict]:
        try:
            response = self.session.get(
                f"{self.url}/rest/api/2/project", timeout=self.timeout
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception:
            return []

    def get_issues(self, jql: str, max_results: int = 1000, start_at: int = 0) -> dict:
        try:
            url = f"{self.url}/rest/api/2/search"
            params = {
                "jql": jql,
                "startAt": start_at,
                "maxResults": max_results,
                "fields": "*all",
            }

            response = self.session.get(url, params=params, timeout=self.timeout)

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
            url = f"{self.url}/rest/api/2/issue/{issue_key}/transitions"
            response = self.session.get(url, timeout=self.timeout)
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
            url = f"{self.url}/rest/api/2/issue/{issue_key}/transitions"
            payload = {"transition": {"id": transition_id}}
            response = self.session.post(url, json=payload, timeout=self.timeout)
            return response.status_code in (200, 204)
        except Exception:
            return False
