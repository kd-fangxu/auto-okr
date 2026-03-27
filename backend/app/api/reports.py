from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
import json

from app.models.database import get_db
from app.services.report_service import generate_report, generate_multi_project_report

router = APIRouter()


class ReportGenerateRequest(BaseModel):
    project_ids: List[int]
    template_id: int
    type: str
    start_date: date
    end_date: date
    authors: Optional[List[str]] = None


@router.post("/generate")
async def generate_new_report(request: ReportGenerateRequest):
    try:
        if len(request.project_ids) == 1:
            # 单项目
            report = await generate_report(
                project_id=request.project_ids[0],
                template_id=request.template_id,
                report_type=request.type,
                start_date=request.start_date,
                end_date=request.end_date,
                authors=request.authors,
            )
        else:
            # 多项目
            report = await generate_multi_project_report(
                project_ids=request.project_ids,
                template_id=request.template_id,
                report_type=request.type,
                start_date=request.start_date,
                end_date=request.end_date,
                authors=request.authors,
            )
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("")
async def get_reports(
    project_id: Optional[int] = None,
    type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
):
    async for db in get_db():
        query = """
            SELECT r.*, t.name as template_name
            FROM reports r
            LEFT JOIN templates t ON r.template_id = t.id
            WHERE 1=1
        """
        params = []

        if project_id:
            query += " AND r.detail LIKE ?"
            params.append(f'%"project_id": {project_id}%')
        if type:
            query += " AND r.type = ?"
            params.append(type)
        if start_date:
            query += " AND date(r.created_at) >= ?"
            params.append(start_date)
        if end_date:
            query += " AND date(r.created_at) <= ?"
            params.append(end_date)
        if keyword:
            # 兼容 SQLite 大小写不敏感的查询，使用 LIKE
            query += " AND (r.detail LIKE ? OR r.content LIKE ?)"
            params.append(f'%{keyword}%')
            params.append(f'%{keyword}%')

        query += " ORDER BY r.created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        
        result = []
        for row in rows:
            report = dict(row)
            # 从 detail 中提取项目名称
            if report.get("detail"):
                try:
                    detail = json.loads(report["detail"])
                    projects = detail.get("projects", [])
                    report["project_names"] = [p["name"] for p in projects]
                    report["project_name"] = "、".join(report["project_names"]) if len(report["project_names"]) <= 3 else f"{report['project_names'][0]} 等 {len(report['project_names'])} 个项目"
                except:
                    report["project_name"] = "未知项目"
            result.append(report)
        return result


@router.get("/{report_id}")
async def get_report(report_id: int):
    async for db in get_db():
        cursor = await db.execute(
            """
            SELECT r.*, t.name as template_name
            FROM reports r
            LEFT JOIN templates t ON r.template_id = t.id
            WHERE r.id = ?
            """,
            (report_id,),
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Report not found")

        result = dict(row)
        # 解析 detail 字段
        if result.get("detail"):
            try:
                result["detail"] = json.loads(result["detail"])
                # 提取项目名称
                projects = result["detail"].get("projects", [])
                result["project_names"] = [p["name"] for p in projects]
                result["project_name"] = "、".join(result["project_names"]) if len(result["project_names"]) <= 3 else f"{result['project_names'][0]} 等 {len(result['project_names'])} 个项目"
            except:
                result["detail"] = None
        return result


class ReportUpdateRequest(BaseModel):
    content: str

@router.put("/{report_id}")
async def update_report(report_id: int, request: ReportUpdateRequest):
    async for db in get_db():
        cursor = await db.execute(
            "UPDATE reports SET content = ? WHERE id = ? RETURNING id", 
            (request.content, report_id)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Report not found")

        await db.commit()
        return {"message": "Report updated"}

@router.delete("/{report_id}")
async def delete_report(report_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "DELETE FROM reports WHERE id = ? RETURNING id", (report_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Report not found")

        await db.commit()
        return {"message": "Report deleted"}


@router.get("/{report_id}/export")
async def export_report(report_id: int, format: str = "markdown"):
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM reports WHERE id = ?", (report_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Report not found")

        report = dict(row)

        if format == "markdown":
            return {
                "content": report["content"],
                "filename": f"report_{report_id}.md",
            }
        elif format == "html":
            import markdown
            html_content = markdown.markdown(report["content"])
            return {
                "content": html_content,
                "filename": f"report_{report_id}.html",
            }
        else:
            raise HTTPException(status_code=400, detail="Unsupported format")
