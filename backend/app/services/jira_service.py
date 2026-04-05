import json
import sys
import os
from pathlib import Path
from typing import Optional

import yaml

from app.models.database import get_db

# 复用 mcp/jira-mcp-python 的 JiraClient
# 支持开发环境和 PyInstaller 打包后环境
if getattr(sys, "_MEIPASS", None):
    # PyInstaller 打包后环境
    MCP_JIRA_DIR = Path(sys._MEIPASS)
else:
    # 开发环境
    MCP_JIRA_DIR = (
        Path(__file__).parent.parent.parent.parent / "mcp" / "jira-mcp-python"
    )

if str(MCP_JIRA_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_JIRA_DIR))

from src.jira_client import JiraClient  # noqa: E402

# 预设查询配置路径
QUERIES_CONFIG_PATH = MCP_JIRA_DIR / "config" / "queries.yaml"

_client: Optional[JiraClient] = None
_cached_config: Optional[dict] = None


async def load_config() -> Optional[dict]:
    """从数据库加载 Jira 配置"""
    async for db in get_db():
        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", ("jira_config",)
        )
        row = await cursor.fetchone()
        if row:
            return json.loads(row["value"])
    return None


async def save_config(url: str, username: str, password: str) -> dict:
    """保存 Jira 配置到数据库"""
    config = {"url": url, "username": username, "password": password}
    config_json = json.dumps(config, ensure_ascii=False)

    async for db in get_db():
        await db.execute(
            """INSERT INTO settings (key, value) VALUES (?, ?)
               ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = CURRENT_TIMESTAMP""",
            ("jira_config", config_json, config_json),
        )
        await db.commit()

    # 重置客户端缓存
    global _client, _cached_config
    _client = None
    _cached_config = None

    return config


def _get_client_sync(config: dict) -> JiraClient:
    """同步方式获取 JiraClient（带缓存）"""
    global _client, _cached_config

    if _client is not None and _cached_config == config:
        return _client

    _client = JiraClient(
        url=config["url"],
        username=config["username"],
        password=config["password"],
    )
    _cached_config = config
    return _client


async def get_client() -> JiraClient:
    """获取 JiraClient，自动加载配置和登录"""
    config = await load_config()
    if not config:
        raise ValueError("Jira 未配置，请先在设置页面配置 Jira 连接信息")

    client = _get_client_sync(config)

    # 尝试验证登录状态，如果 Jira 不可达则快速失败（不阻塞其他请求）
    if not client._logged_in:
        try:
            projects = client.get_projects()
            if not projects:
                if not client.login():
                    raise RuntimeError("Jira 登录失败，请检查配置")
        except RuntimeError:
            raise
        except Exception:
            # 连接超时等异常不阻塞，允许后续请求继续执行
            pass

    return client


async def test_connection(url: str, username: str, password: str) -> dict:
    """测试 Jira 连接"""
    try:
        client = JiraClient(url=url, username=username, password=password)
        if client.login():
            projects = client.get_projects()
            return {
                "success": True,
                "message": f"连接成功，可访问 {len(projects)} 个项目",
            }
        else:
            return {"success": False, "message": "登录失败，请检查用户名和密码"}
    except Exception as e:
        return {"success": False, "message": f"连接失败: {str(e)}"}


async def resolve_current_user(jql: str) -> str:
    """将 currentUser() 替换为实际用户名（兼容旧版 Jira Server）"""
    if "currentUser()" not in jql:
        return jql

    config = await load_config()
    if not config:
        return jql

    username = config.get("username", "")
    if not username:
        return jql

    return jql.replace("currentUser()", f'"{username}"')


async def get_issues(jql: str, max_results: int = 20, start_at: int = 0) -> dict:
    """获取 Jira issues（支持分页）"""
    client = await get_client()
    return client.get_issues(jql, max_results, start_at)


async def get_transitions(issue_key: str) -> list[dict]:
    """获取 issue 可用的状态变更"""
    client = await get_client()
    return client.get_transitions(issue_key)


async def do_transition(issue_key: str, transition_id: str) -> bool:
    """执行状态变更"""
    client = await get_client()
    return client.do_transition(issue_key, transition_id)


async def get_projects() -> list[dict]:
    """获取 Jira 项目列表"""
    client = await get_client()
    return client.get_projects()


def get_queries() -> list[dict]:
    """获取预设查询列表"""
    if not QUERIES_CONFIG_PATH.exists():
        return []

    try:
        with open(QUERIES_CONFIG_PATH, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
            return data.get("queries", [])
    except Exception:
        return []


async def get_config_masked() -> Optional[dict]:
    """获取脱敏后的配置"""
    config = await load_config()
    if not config:
        return None
    return {
        "url": config.get("url", ""),
        "username": config.get("username", ""),
        "password": "***" if config.get("password") else "",
    }


async def save_setting(key: str, value: str):
    """保存通用设置到数据库"""
    async for db in get_db():
        await db.execute(
            """INSERT INTO settings (key, value) VALUES (?, ?)
               ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = CURRENT_TIMESTAMP""",
            (key, value, value),
        )
        await db.commit()


async def get_setting(key: str) -> Optional[str]:
    """获取通用设置"""
    async for db in get_db():
        cursor = await db.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = await cursor.fetchone()
        if row:
            return row["value"]
    return None
