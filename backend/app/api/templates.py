from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.models.database import get_db

router = APIRouter()


class TemplateCreate(BaseModel):
    name: str
    type: str
    prompt: str
    is_default: bool = False


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    prompt: Optional[str] = None
    is_default: Optional[bool] = None


@router.get("")
async def get_templates():
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM templates ORDER BY created_at DESC"
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


@router.post("")
async def create_template(template: TemplateCreate):
    async for db in get_db():
        cursor = await db.execute(
            "INSERT INTO templates (name, type, prompt, is_default) VALUES (?, ?, ?, ?) RETURNING *",
            (template.name, template.type, template.prompt, template.is_default),
        )
        row = await cursor.fetchone()
        await db.commit()
        return dict(row)


@router.put("/{template_id}")
async def update_template(template_id: int, template: TemplateUpdate):
    async for db in get_db():
        updates = []
        values = []

        if template.name is not None:
            updates.append("name = ?")
            values.append(template.name)
        if template.type is not None:
            updates.append("type = ?")
            values.append(template.type)
        if template.prompt is not None:
            updates.append("prompt = ?")
            values.append(template.prompt)
        if template.is_default is not None:
            updates.append("is_default = ?")
            values.append(template.is_default)

        if not updates:
            raise HTTPException(status_code=400, detail="No fields to update")

        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(template_id)

        query = f"UPDATE templates SET {', '.join(updates)} WHERE id = ? RETURNING *"
        cursor = await db.execute(query, values)
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Template not found")

        await db.commit()
        return dict(row)


@router.delete("/{template_id}")
async def delete_template(template_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "DELETE FROM templates WHERE id = ? RETURNING id", (template_id,)
        )
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Template not found")

        await db.commit()
        return {"message": "Template deleted"}