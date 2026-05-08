import os
import sys
import asyncio
import logging
import logging.handlers
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.api import router as api_router
from app.models.database import init_db
from app.tasks.scheduler import start_scheduler, stop_scheduler

load_dotenv()


def setup_logging():
    data_dir = os.environ.get("AUTO_OKR_DATA_DIR", "")
    if not data_dir:
        data_dir = os.environ.get("AUTO_OKR_DATA_DIR")
    if not data_dir:
        for arg in sys.argv:
            if arg.startswith("--data-dir="):
                data_dir = arg.split("=", 1)[1].strip()
                break

    log_dir = Path(data_dir) / "logs" if data_dir else Path(__file__).parent.parent.parent / "data" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "backend.log"
    rotation_handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    rotation_handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    )
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(rotation_handler)
    if not root_logger.handlers or all(
        isinstance(h, logging.handlers.RotatingFileHandler) for h in root_logger.handlers
    ):
        console = logging.StreamHandler(sys.stdout)
        console.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
        )
        root_logger.addHandler(console)


setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await start_scheduler()
    yield
    await stop_scheduler()


app = FastAPI(
    title="Auto-OKR",
    description="AI-powered work report generator",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "Auto-OKR API Server"}