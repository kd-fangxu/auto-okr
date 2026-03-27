from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import json

from app.models.database import get_db
from app.tasks.scheduler import add_job, remove_job, run_job_now

router = APIRouter()


class ScheduledTaskCreate(BaseModel):
    name: str
    type: str
    cron_expression: Optional[str] = None
    project_ids: List[int]
    authors: Optional[List[str]] = None
    template_id: int
    enabled: bool = True


class ScheduledTaskUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    cron_expression: Optional[str] = None
    project_ids: Optional[List[int]] = None
    authors: Optional[List[str]] = None
    template_id: Optional[int] = None
    enabled: Optional[bool] = None


@router.get("")
async def get_scheduled_tasks():
    async for db in get_db():
        cursor = await db.execute(
            """
            SELECT st.*, t.name as template_name
            FROM scheduled_tasks st
            LEFT JOIN templates t ON st.template_id = t.id
            ORDER BY st.created_at DESC
            """
        )
        rows = await cursor.fetchall()
        tasks = []
        for row in rows:
            task = dict(row)
            task["project_ids"] = json.loads(task["project_ids"]) if task["project_ids"] else []
            task["authors"] = json.loads(task["authors"]) if task["authors"] else []
            tasks.append(task)
        return tasks


@router.post("")
async def create_scheduled_task(task: ScheduledTaskCreate):
    async for db in get_db():
        cursor = await db.execute(
            """
            INSERT INTO scheduled_tasks 
            (name, type, cron_expression, project_ids, authors, template_id, enabled)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            RETURNING *
            """,
            (
                task.name,
                task.type,
                task.cron_expression,
                json.dumps(task.project_ids),
                json.dumps(task.authors) if task.authors else None,
                task.template_id,
                task.enabled,
            ),
        )
        row = await cursor.fetchone()
        await db.commit()

        new_task = dict(row)
        new_task["project_ids"] = json.loads(new_task["project_ids"]) if new_task["project_ids"] else []
        new_task["authors"] = json.loads(new_task["authors"]) if new_task["authors"] else []

        if task.enabled and task.cron_expression:
            await add_job(new_task)

        return new_task


@router.put("/{task_id}")
async def update_scheduled_task(task_id: int, task: ScheduledTaskUpdate):
    async for db in get_db():
        updates = []
        values = []

        if task.name is not None:
            updates.append("name = ?")
            values.append(task.name)
        if task.type is not None:
            updates.append("type = ?")
            values.append(task.type)
        if task.cron_expression is not None:
            updates.append("cron_expression = ?")
            values.append(task.cron_expression)
        if task.project_ids is not None:
            updates.append("project_ids = ?")
            values.append(json.dumps(task.project_ids))
        if task.authors is not None:
            updates.append("authors = ?")
            values.append(json.dumps(task.authors) if task.authors else None)
        if task.template_id is not None:
            updates.append("template_id = ?")
            values.append(task.template_id)
        if task.enabled is not None:
            updates.append("enabled = ?")
            values.append(task.enabled)

        if not updates:
            raise HTTPException(status_code=400, detail="No fields to update")

        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(task_id)

        query = f"UPDATE scheduled_tasks SET {', '.join(updates)} WHERE id = ? RETURNING *"
        cursor = await db.execute(query, values)
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Task not found")

        await db.commit()

        updated_task = dict(row)
        updated_task["project_ids"] = json.loads(updated_task["project_ids"]) if updated_task["project_ids"] else []
        updated_task["authors"] = json.loads(updated_task["authors"]) if updated_task["authors"] else []

        await remove_job(task_id)
        if updated_task["enabled"] and updated_task["cron_expression"]:
            await add_job(updated_task)

        return updated_task


@router.delete("/{task_id}")
async def delete_scheduled_task(task_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "DELETE FROM scheduled_tasks WHERE id = ? RETURNING id", (task_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Task not found")

        await db.commit()
        await remove_job(task_id)
        return {"message": "Task deleted"}


@router.post("/{task_id}/run")
async def run_task_now(task_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM scheduled_tasks WHERE id = ?", (task_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Task not found")

        task = dict(row)
        task["project_ids"] = json.loads(task["project_ids"]) if task["project_ids"] else []

    try:
        await run_job_now(task)
        return {"message": "Task executed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))