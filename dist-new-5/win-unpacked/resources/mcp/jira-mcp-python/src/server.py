import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# Load .env from same directory
base_dir = Path(__file__).parent.parent
env_path = base_dir / ".env"
if env_path.exists():
    load_dotenv(env_path)

from fastmcp import FastMCP
from .jira_client import JiraClient
from .queries import QueryManager

mcp = FastMCP("jira-mcp")

_jira_client: JiraClient = None
_query_manager: QueryManager = None


def get_jira_client() -> JiraClient:
    global _jira_client
    if _jira_client is None:
        _jira_client = JiraClient()
        if not _jira_client.login():
            raise RuntimeError("Failed to login to Jira")
    return _jira_client


def get_query_manager() -> QueryManager:
    global _query_manager
    if _query_manager is None:
        _query_manager = QueryManager()
    return _query_manager


@mcp.tool()
def get_issues(jql: str = None, query_name: str = None) -> str:
    """
    Get Jira issues using custom JQL or a saved query.

    Args:
        jql: Custom JQL query string
        query_name: Name of a saved query from queries.yaml

    Returns:
        JSON string of issues
    """
    if not jql and not query_name:
        return json.dumps(
            {"error": "Please provide either jql or query_name"}, ensure_ascii=False
        )

    if query_name and not jql:
        qm = get_query_manager()
        query = qm.get_query(query_name)
        if not query:
            return json.dumps(
                {"error": f"Query '{query_name}' not found"}, ensure_ascii=False
            )
        jql = query.jql

    jira = get_jira_client()
    issues = jira.get_issues(jql)

    return json.dumps(
        {"count": len(issues), "issues": issues}, ensure_ascii=False, default=str
    )


@mcp.tool()
def get_projects() -> str:
    """
    Get list of Jira projects accessible to the user.

    Returns:
        JSON string of projects
    """
    jira = get_jira_client()
    projects = jira.get_projects()

    return json.dumps(
        {"count": len(projects), "projects": projects}, ensure_ascii=False, default=str
    )


@mcp.tool()
def list_saved_queries() -> str:
    """
    List all saved queries from queries.yaml.

    Returns:
        JSON string of saved queries
    """
    qm = get_query_manager()
    queries = qm.list_queries()

    return json.dumps(
        {
            "count": len(queries),
            "queries": [
                {"name": q.name, "description": q.description, "jql": q.jql}
                for q in queries
            ],
        },
        ensure_ascii=False,
    )


@mcp.tool()
def ping() -> str:
    """
    Health check endpoint.

    Returns:
        Pong response
    """
    return "pong"


def main():
    print("Jira MCP Server initialized", file=sys.stderr)
    mcp.run()


if __name__ == "__main__":
    main()
