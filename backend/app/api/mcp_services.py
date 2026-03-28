import json
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.models.database import get_db

router = APIRouter()


class McpServiceCreate(BaseModel):
    name: str
    display_name: str
    description: Optional[str] = None
    enabled: bool = True
    port: int
    config_schema: Optional[str] = None
    config: Optional[str] = None
    command: Optional[str] = None


class McpServiceUpdate(BaseModel):
    display_name: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    port: Optional[int] = None
    config_schema: Optional[str] = None
    config: Optional[str] = None
    command: Optional[str] = None


class McpServiceResponse(BaseModel):
    id: int
    name: str
    display_name: str
    description: Optional[str]
    enabled: int
    port: int
    config_schema: Optional[str]
    config: Optional[str]
    command: Optional[str]
    created_at: str
    updated_at: str


@router.get("")
async def get_mcp_services():
    async for db in get_db():
        cursor = await db.execute("SELECT * FROM mcp_services ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


@router.get("/{service_id}")
async def get_mcp_service(service_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM mcp_services WHERE id = ?", (service_id,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Service not found")
        return dict(row)


@router.post("")
async def create_mcp_service(service: McpServiceCreate):
    if service.port < 8090 or service.port > 8099:
        raise HTTPException(status_code=400, detail="Port must be between 8090-8099")

    async for db in get_db():
        cursor = await db.execute(
            "SELECT id FROM mcp_services WHERE name = ? OR port = ?",
            (service.name, service.port),
        )
        existing = await cursor.fetchone()
        if existing:
            raise HTTPException(
                status_code=400, detail="Service name or port already exists"
            )

        cursor = await db.execute(
            """INSERT INTO mcp_services 
               (name, display_name, description, enabled, port, config_schema, config, command)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING *""",
            (
                service.name,
                service.display_name,
                service.description,
                1 if service.enabled else 0,
                service.port,
                service.config_schema,
                service.config,
                service.command,
            ),
        )
        row = await cursor.fetchone()
        await db.commit()
        return dict(row)


@router.put("/{service_id}")
async def update_mcp_service(service_id: int, service: McpServiceUpdate):
    async for db in get_db():
        updates = []
        values = []

        if service.display_name is not None:
            updates.append("display_name = ?")
            values.append(service.display_name)
        if service.description is not None:
            updates.append("description = ?")
            values.append(service.description)
        if service.enabled is not None:
            updates.append("enabled = ?")
            values.append(1 if service.enabled else 0)
        if service.port is not None:
            if service.port < 8090 or service.port > 8099:
                raise HTTPException(
                    status_code=400, detail="Port must be between 8090-8099"
                )
            updates.append("port = ?")
            values.append(service.port)
        if service.config_schema is not None:
            updates.append("config_schema = ?")
            values.append(service.config_schema)
        if service.config is not None:
            updates.append("config = ?")
            values.append(service.config)
        if service.command is not None:
            updates.append("command = ?")
            values.append(service.command)

        if not updates:
            raise HTTPException(status_code=400, detail="No fields to update")

        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(service_id)

        query = f"UPDATE mcp_services SET {', '.join(updates)} WHERE id = ? RETURNING *"
        cursor = await db.execute(query, values)
        row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Service not found")

        await db.commit()
        return dict(row)


@router.delete("/{service_id}")
async def delete_mcp_service(service_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "DELETE FROM mcp_services WHERE id = ? RETURNING id", (service_id,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Service not found")
        await db.commit()
        return {"message": "Service deleted"}


@router.post("/{service_id}/start")
async def start_mcp_service(service_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM mcp_services WHERE id = ?", (service_id,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Service not found")

        service = dict(row)
        if not service.get("enabled"):
            raise HTTPException(status_code=400, detail="Service is disabled")

        return {"message": "Service start requested", "service": service}


@router.post("/{service_id}/stop")
async def stop_mcp_service(service_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM mcp_services WHERE id = ?", (service_id,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Service not found")

        return {"message": "Service stop requested", "service": dict(row)}


@router.get("/{service_id}/status")
async def get_mcp_service_status(service_id: int):
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM mcp_services WHERE id = ?", (service_id,)
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Service not found")

        service = dict(row)
        return {
            "id": service["id"],
            "name": service["name"],
            "display_name": service["display_name"],
            "enabled": bool(service["enabled"]),
            "port": service["port"],
            "running": False,
        }
