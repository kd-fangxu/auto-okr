from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional

from app.services import jira_service

router = APIRouter()


class JiraConfig(BaseModel):
    url: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    run_in_background: Optional[bool] = None


class JiraTestRequest(BaseModel):
    url: str
    username: str
    password: str


@router.get("/config")
async def get_jira_config():
    """获取 Jira 配置（密码脱敏）"""
    config = await jira_service.get_config_masked()
    if not config:
        return {"configured": False}
    return {"configured": True, **config}


@router.post("/config")
async def save_jira_config(config: JiraConfig):
    """保存 Jira 配置"""
    result = {}

    # 保存 Jira 连接配置
    if config.url and config.username and config.password:
        saved = await jira_service.save_config(config.url, config.username, config.password)
        result = {
            "message": "配置保存成功",
            "url": saved["url"],
            "username": saved["username"],
        }

    # 保存通用设置（如后台运行）
    if config.run_in_background is not None:
        await jira_service.save_setting("run_in_background", str(config.run_in_background))
        result["message"] = "设置已保存"

    return result


@router.post("/test")
async def test_jira_connection(req: JiraTestRequest):
    """测试 Jira 连接"""
    result = await jira_service.test_connection(req.url, req.username, req.password)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.get("/issues")
async def get_jira_issues(
    jql: Optional[str] = None,
    query_name: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    """获取 Jira issues（支持分页）"""
    final_jql = jql

    if query_name and not final_jql:
        queries = jira_service.get_queries()
        for q in queries:
            if q["name"] == query_name:
                final_jql = q["jql"]
                break
        if not final_jql:
            raise HTTPException(
                status_code=400, detail=f"预设查询 '{query_name}' 不存在"
            )

    if not final_jql:
        raise HTTPException(status_code=400, detail="请提供 jql 或 query_name 参数")

    # 替换 currentUser() 为实际用户名（兼容旧版 Jira Server）
    final_jql = await jira_service.resolve_current_user(final_jql)

    start_at = (page - 1) * page_size

    try:
        result = await jira_service.get_issues(final_jql, page_size, start_at)
        return {
            "count": len(result.get("issues", [])),
            "issues": result.get("issues", []),
            "total": result.get("total", 0),
            "page": page,
            "page_size": page_size,
            "total_pages": (result.get("total", 0) + page_size - 1) // page_size,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取 issues 失败: {str(e)}")


@router.get("/projects")
async def get_jira_projects():
    """获取 Jira 项目列表"""
    try:
        projects = await jira_service.get_projects()
        return {"count": len(projects), "projects": projects}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目列表失败: {str(e)}")


@router.get("/queries")
async def get_jira_queries():
    """获取预设查询列表"""
    queries = jira_service.get_queries()
    # 将 currentUser() 替换为实际用户名，方便前端展示
    resolved = []
    for q in queries:
        qj = dict(q)
        qj["jql"] = await jira_service.resolve_current_user(qj.get("jql", ""))
        resolved.append(qj)
    return {"count": len(resolved), "queries": resolved}


@router.get("/issues/{issue_key}/transitions")
async def get_issue_transitions(issue_key: str):
    """获取 issue 可用的状态变更"""
    try:
        transitions = await jira_service.get_transitions(issue_key)
        return {"transitions": transitions}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取状态变更失败: {str(e)}")


@router.post("/issues/{issue_key}/transitions")
async def do_issue_transition(issue_key: str, body: dict):
    """执行状态变更"""
    transition_id = body.get("transition_id")
    if not transition_id:
        raise HTTPException(status_code=400, detail="缺少 transition_id 参数")

    try:
        success = await jira_service.do_transition(issue_key, transition_id)
        if success:
            return {"message": "状态变更成功"}
        else:
            raise HTTPException(status_code=400, detail="状态变更失败")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"状态变更失败: {str(e)}")
