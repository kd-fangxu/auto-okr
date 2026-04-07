# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Auto-OKR is an AI-driven work report generator that automatically generates daily, weekly, and monthly reports from Git commit records. It's a desktop application built with Electron, Vue 3, and Python FastAPI.

## Development Commands

```bash
# Install all dependencies (root + backend + frontend)
npm run install:all

# Development mode (runs backend, frontend, and electron concurrently)
npm run dev

# Run components individually
npm run dev:backend   # Python FastAPI on http://127.0.0.1:8000
npm run dev:frontend  # Vue dev server on http://localhost:5173
npm run dev:electron  # Electron app

# Build for distribution
npm run build         # Full build (frontend + electron)
npm run build:win     # Windows only
npm run build:mac    # macOS only
```

## Architecture

### Three-Layer Architecture

1. **Electron Shell** (`electron/`) - Desktop application wrapper
   - `main.js` - Main process: window management, backend process spawning, IPC handlers
   - `mcp-manager.js` - Manages MCP (Model Context Protocol) service processes
   - `preload.js` - Secure bridge between main and renderer processes

2. **Vue 3 Frontend** (`frontend/src/`)
   - `views/` - Page components organized by feature: `okr/` (reports, templates, tasks, Jira), `ai/` (pipelines, monitoring)
   - `stores/` - Pinia stores: `project.ts`, `report.ts`, `setting.ts`, `task.ts`, `template.ts`, `a8.ts`, `jira.ts`
   - `api/` - Axios-based API clients
   - Routes use hash history (`/#/`)

3. **Python Backend** (`backend/app/`)
   - `main.py` - FastAPI app with CORS, lifespan events (db init, scheduler start)
   - `api/` - API routes
   - `models/database.py` - SQLite async access via aiosqlite, auto-migration
   - `services/` - Business logic: `report_service.py`, `git_service.py`, `ai_service.py`, `a8_service.py`, `jira_service.py`
   - `tasks/scheduler.py` - APScheduler-based cron job execution

### Key Data Models

- **projects** - Git repositories to track (name, path, git_path, enabled)
- **templates** - Report prompt templates (daily/weekly/monthly/custom types)
- **reports** - Generated reports with content and metadata
- **scheduled_tasks** - Cron-based automated report generation
- **mcp_services** - External MCP service configurations (Jira sync, Echo)
- **settings** - Key-value configuration storage

### Report Generation Flow

1. Scheduled task triggers or user手动 triggers
2. `scheduler.py` calls `report_service.generate_report()` or `generate_multi_project_report()`
3. `git_service.py` extracts commits from configured Git paths within date range
4. `ai_service.py` calls AI model (OpenAI/Claude compatible) with template prompt
5. Report saved to database and returned to frontend

### A8 Integration

The backend includes `a8_service.py` and `a8_auto_fill_agent.py` for workhour tracking integration with an external A8 system. This is separate from the main OKR report generation.

### MCP Services

External MCP services run as separate processes managed by `mcp-manager.js`. Services are defined in `scripts/` (jira-sync, jira-mcp-python, etc.) and configured via the database `mcp_services` table.

## Backend Port Configuration

The backend port defaults to 8000. The Electron main process waits for the backend to be ready before loading the frontend. Use `AUTO_OKR_DATA_DIR` environment variable or `--data-dir` CLI argument to configure data directory location.

## A8 Integration Notes

### URL Trailing Slash Bug

The A8 service URL must NOT have a trailing slash. If the database contains `http://pp.bosssoft.com.cn:28101/` (with trailing slash), login will fail with "未获取到有效 Cookie" because the code appends `/seeyon/main.do` resulting in double slash (`//seeyon/...`).

**Fix applied in `backend/app/services/a8_service.py`:**
- Line 66: `base_url = a8_url.rstrip("/")` strips trailing slashes before constructing URLs

### A8 Template ID

The correct template_id is `17753127188530` (not `6207023474915167786`).

### A8 cap4 REST API

The system has been updated to use the cap4 REST API (`/seeyon/rest/cap4/form/saveOrUpdate`) for submitting work hours. This requires:

1. Valid A8 session (cookie-based authentication)
2. Correct request headers including Referer from the cap4 form page
3. Proper content structure with formmain_0471 fields

The API returns different error codes:
- `1003`: "操作异常" - usually means validation error
- `3003`: Data validation error with detailed field info in response
- `3006`: "无权操作" - session/permission issue
