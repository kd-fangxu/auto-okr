from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
from pathlib import Path

from app.models.database import get_db

router = APIRouter()


class ProjectCreate(BaseModel):
    name: str
    path: str
    git_path: Optional[str] = None
    enabled: bool = True


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    path: Optional[str] = None
    git_path: Optional[str] = None
    enabled: Optional[bool] = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    path: str
    git_path: Optional[str]
    enabled: bool
    created_at: str
    updated_at: str


@router.get("")
async def get_projects():
    async for db in get_db():
        cursor = await db.execute("SELECT * FROM projects ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


@router.post("")
async def create_project(project: ProjectCreate):
    if not os.path.exists(project.path):
        raise HTTPException(status_code=400, detail="Path does not exist")

    git_path = project.git_path if project.git_path else project.path
    git_dir = Path(git_path) / ".git"
    if not git_dir.exists():
        raise HTTPException(status_code=400, detail="Not a git repository")

    async for db in get_db():
        cursor = await db.execute(
            "INSERT INTO projects (name, path, git_path, enabled) VALUES (?, ?, ?, ?) RETURNING *",
            (project.name, project.path, project.git_path, project.enabled),
        )
        row = await cursor.fetchone()
        await db.commit()
        return dict(row)


@router.put("/{project_id}")
async def update_project(project_id: int, project: ProjectUpdate):
    async for db in get_db():
        updates = []
        values = []

        if project.name is not None:
            updates.append("name = ?")
            values.append(project.name)
        if project.path is not None:
            updates.append("path = ?")
            values.append(project.path)
        if project.git_path is not None:
            updates.append("git_path = ?")
            values.append(project.git_path)
        if project.enabled is not None:
            updates.append("enabled = ?")
            values.append(project.enabled)

        if not updates:
            raise HTTPException(status_code=400, detail="No fields to update")

        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(project_id)

        query = f"UPDATE projects SET {', '.join(updates)} WHERE id = ? RETURNING *"
        cursor = await db.execute(query, values)
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Project not found")

        await db.commit()
        return dict(row)


@router.delete("/{project_id}")
async def delete_project(project_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "DELETE FROM projects WHERE id = ? RETURNING id", (project_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Project not found")

        await db.commit()
        return {"message": "Project deleted"}


@router.post("/{project_id}/validate")
async def validate_project(project_id: int):
    async for db in get_db():
        cursor = await db.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Project not found")

        project = dict(row)
        path = Path(project["path"])

        if not path.exists():
            return {"valid": False, "message": "Path does not exist"}

        git_path = Path(project["git_path"]) if project.get("git_path") else path
        git_dir = git_path / ".git"
        if not git_dir.exists():
            return {"valid": False, "message": "Not a git repository"}

        return {"valid": True, "message": "Valid git repository"}
