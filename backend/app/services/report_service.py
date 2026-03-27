import json
from datetime import date
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.models.database import get_db
from app.services.git_service import get_commits
from app.services.ai_service import generate_content, clean_prompt, create_log_entry


def dedup_commits(commits: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """按 hash 去重提交记录"""
    seen = set()
    unique_commits = []
    for c in commits:
        if c["hash"] not in seen:
            seen.add(c["hash"])
            unique_commits.append(c)
    return unique_commits

def build_commits_text_single(commits: List[Dict[str, Any]]) -> str:
    """构建单项目提交文本"""
    if not commits:
        return "该时间段内没有提交记录。"
    commits_text = "\n".join(
        [f"- [{c['date'][:10]}] {c['message']}" for c in commits]
    )
    return clean_prompt(commits_text)

def build_commits_text_multi(projects_data: List[Dict[str, Any]]) -> str:
    """构建多项目提交文本"""
    all_commits_text = []
    for p in projects_data:
        if p["commits"]:
            commits_lines = "\n".join(
                [f"  - [{c['date'][:10]}] {c['message']}" for c in p["commits"]]
            )
            all_commits_text.append(f"### {p['name']}\n{commits_lines}")
        else:
            all_commits_text.append(f"### {p['name']}\n（无提交记录）")
    commits_text = "\n\n".join(all_commits_text)
    return clean_prompt(commits_text)


async def generate_report(
    project_id: int,
    template_id: int,
    report_type: str,
    start_date: date,
    end_date: date,
    authors: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """生成单项目报告"""
    logs = []
    
    logs.append(create_log_entry("开始", "info", f"生成{report_type}报告"))
    
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM projects WHERE id = ?", (project_id,)
        )
        project = await cursor.fetchone()
        if not project:
            raise ValueError("Project not found")
        project = dict(project)
        logs.append(create_log_entry("项目", "success", f"项目: {project['name']}"))

        cursor = await db.execute(
            "SELECT * FROM templates WHERE id = ?", (template_id,)
        )
        template = await cursor.fetchone()
        if not template:
            raise ValueError("Template not found")
        template = dict(template)
        logs.append(create_log_entry("模板", "success", f"模板: {template['name']}"))

        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", ("model_config",)
        )
        row = await cursor.fetchone()
        if not row:
            raise ValueError("AI model not configured")
        model_config = json.loads(row["value"])
        logs.append(create_log_entry("配置", "success", f"模型: {model_config.get('model_name')}"))

    # 获取提交记录
    all_commits = []
    if authors:
        for author in authors:
            logs.append(create_log_entry("Git", "info", f"获取 {author} 的提交记录..."))
            commits = await get_commits(project["path"], start_date, end_date, author)
            all_commits.extend(commits)
    else:
        logs.append(create_log_entry("Git", "info", "获取所有提交记录..."))
        all_commits = await get_commits(project["path"], start_date, end_date)
    
    # 去重（按 hash）
    all_commits = dedup_commits(all_commits)
    
    logs.append(create_log_entry("Git", "success", f"获取到 {len(all_commits)} 条提交记录"))

    # 构建提交文本
    commits_text = build_commits_text_single(all_commits)

    # 构建 prompt
    user_prompt = template["prompt"].format(
        project_name=project["name"],
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        commits=commits_text,
    )
    system_prompt = "你是一个专业的工作报告生成助手。请根据Git提交记录生成结构清晰的工作报告，使用Markdown格式输出。"

    # 调用 AI
    content, ai_logs = await generate_content(model_config, system_prompt, user_prompt)
    logs.extend(ai_logs)

    # 构建详情
    detail = {
        "projects": [{
            "id": project["id"],
            "name": project["name"],
            "path": project["path"],
            "commits": all_commits,
            "commits_count": len(all_commits),
        }],
        "template_name": template["name"],
        "template_prompt": template["prompt"],
        "system_prompt": system_prompt,
        "user_prompt": user_prompt,
        "authors": authors,
        "model": model_config.get("model_name"),
        "logs": logs,
    }

    # 保存到数据库
    async for db in get_db():
        cursor = await db.execute(
            """
            INSERT INTO reports 
            (project_id, template_id, type, start_date, end_date, content, detail)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            RETURNING *
            """,
            (project_id, template_id, report_type, start_date.isoformat(), 
             end_date.isoformat(), content, json.dumps(detail, ensure_ascii=False)),
        )
        report = await cursor.fetchone()
        await db.commit()

        result = dict(report)
        result["detail"] = detail
        return result


async def generate_multi_project_report(
    project_ids: List[int],
    template_id: int,
    report_type: str,
    start_date: date,
    end_date: date,
    authors: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """生成多项目报告"""
    logs = []
    
    logs.append(create_log_entry("开始", "info", f"生成{report_type}报告（{len(project_ids)} 个项目）"))
    
    async for db in get_db():
        # 获取模板
        cursor = await db.execute(
            "SELECT * FROM templates WHERE id = ?", (template_id,)
        )
        template = await cursor.fetchone()
        if not template:
            raise ValueError("Template not found")
        template = dict(template)
        logs.append(create_log_entry("模板", "success", f"模板: {template['name']}"))

        # 获取模型配置
        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", ("model_config",)
        )
        row = await cursor.fetchone()
        if not row:
            raise ValueError("AI model not configured")
        model_config = json.loads(row["value"])
        logs.append(create_log_entry("配置", "success", f"模型: {model_config.get('model_name')}"))

    # 按项目获取提交记录
    projects_data = []
    total_commits = 0
    
    for project_id in project_ids:
        async for db in get_db():
            cursor = await db.execute(
                "SELECT * FROM projects WHERE id = ?", (project_id,)
            )
            project = await cursor.fetchone()
            if not project:
                continue
            project = dict(project)
            
            logs.append(create_log_entry("项目", "info", f"处理项目: {project['name']}"))
            
            # 获取提交记录
            project_commits = []
            if authors:
                for author in authors:
                    commits = await get_commits(project["path"], start_date, end_date, author)
                    project_commits.extend(commits)
            else:
                project_commits = await get_commits(project["path"], start_date, end_date)
            
            # 去重
            project_commits = dedup_commits(project_commits)
            
            logs.append(create_log_entry("Git", "success", f"{project['name']}: {len(project_commits)} 条提交"))
            total_commits += len(project_commits)
            
            projects_data.append({
                "id": project["id"],
                "name": project["name"],
                "path": project["path"],
                "commits": project_commits,
                "commits_count": len(project_commits),
            })

    logs.append(create_log_entry("汇总", "success", f"共 {total_commits} 条提交记录"))

    # 构建合并的提交文本
    commits_text = build_commits_text_multi(projects_data)

    # 构建项目列表文本
    project_names = "、".join([p["name"] for p in projects_data])

    # 构建 prompt
    user_prompt = template["prompt"].format(
        project_name=project_names,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        commits=commits_text,
    )
    system_prompt = "你是一个专业的工作报告生成助手。请根据Git提交记录生成结构清晰的工作报告，使用Markdown格式输出。如果有多个项目，请按项目分别总结。"

    # 调用 AI
    content, ai_logs = await generate_content(model_config, system_prompt, user_prompt)
    logs.extend(ai_logs)

    # 构建详情
    detail = {
        "projects": projects_data,
        "template_name": template["name"],
        "template_prompt": template["prompt"],
        "system_prompt": system_prompt,
        "user_prompt": user_prompt,
        "authors": authors,
        "model": model_config.get("model_name"),
        "total_commits": total_commits,
        "logs": logs,
    }

    # 保存到数据库（使用第一个项目的 ID 作为主项目）
    async for db in get_db():
        cursor = await db.execute(
            """
            INSERT INTO reports 
            (project_id, template_id, type, start_date, end_date, content, detail)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            RETURNING *
            """,
            (project_ids[0], template_id, report_type, start_date.isoformat(),
             end_date.isoformat(), content, json.dumps(detail, ensure_ascii=False)),
        )
        report = await cursor.fetchone()
        await db.commit()

        result = dict(report)
        result["detail"] = detail
        return result
