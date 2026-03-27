from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import json

from app.models.database import get_db

router = APIRouter()


class ModelConfig(BaseModel):
    provider: str = "openai"
    api_key: str
    base_url: Optional[str] = None
    model_name: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: int = 2000


class ModelTestRequest(BaseModel):
    config: ModelConfig


@router.get("/model")
async def get_model_config():
    async for db in get_db():
        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", ("model_config",)
        )
        row = await cursor.fetchone()
        if row:
            return json.loads(row["value"])
        return {}


@router.post("/model")
async def save_model_config(config: ModelConfig):
    config_dict = config.model_dump()
    async for db in get_db():
        await db.execute(
            """
            INSERT INTO settings (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET
                value = excluded.value,
                updated_at = CURRENT_TIMESTAMP
            """,
            ("model_config", json.dumps(config_dict)),
        )
        await db.commit()
    return {"message": "Model config saved", "config": config_dict}


@router.post("/model/test")
async def test_model_connection(request: ModelTestRequest):
    try:
        from app.services.ai_service import test_connection

        result = await test_connection(request.config.model_dump())
        return {"success": True, "message": "Connection successful", "result": result}
    except Exception as e:
        return {"success": False, "message": str(e)}