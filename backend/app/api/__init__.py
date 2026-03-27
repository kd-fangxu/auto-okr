from fastapi import APIRouter
from .settings import router as settings_router
from .projects import router as projects_router
from .templates import router as templates_router
from .reports import router as reports_router
from .tasks import router as tasks_router

router = APIRouter()

router.include_router(settings_router, prefix="/settings", tags=["settings"])
router.include_router(projects_router, prefix="/projects", tags=["projects"])
router.include_router(templates_router, prefix="/templates", tags=["templates"])
router.include_router(reports_router, prefix="/reports", tags=["reports"])
router.include_router(tasks_router, prefix="/scheduled-tasks", tags=["tasks"])