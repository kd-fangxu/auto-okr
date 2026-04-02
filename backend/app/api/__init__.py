from fastapi import APIRouter
from .settings import router as settings_router
from .projects import router as projects_router
from .templates import router as templates_router
from .reports import router as reports_router
from .tasks import router as tasks_router
from .mcp_services import router as mcp_services_router
from .jira import router as jira_router
from .a8 import router as a8_router

router = APIRouter()

router.include_router(settings_router, prefix="/settings", tags=["settings"])
router.include_router(projects_router, prefix="/projects", tags=["projects"])
router.include_router(templates_router, prefix="/templates", tags=["templates"])
router.include_router(reports_router, prefix="/reports", tags=["reports"])
router.include_router(tasks_router, prefix="/scheduled-tasks", tags=["tasks"])
router.include_router(
    mcp_services_router, prefix="/mcp-services", tags=["mcp-services"]
)
router.include_router(jira_router, prefix="/jira", tags=["jira"])
router.include_router(a8_router, prefix="/a8", tags=["a8"])
