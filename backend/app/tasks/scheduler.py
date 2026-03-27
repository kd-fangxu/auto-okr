import json
from datetime import datetime, date, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.models.database import get_db
from app.services.report_service import generate_report, generate_multi_project_report

scheduler = AsyncIOScheduler()


def get_cron_expression(task_type: str) -> str:
    if task_type == "daily":
        return "0 18 * * *"
    elif task_type == "weekly":
        return "0 18 * * 5"
    elif task_type == "monthly":
        return "0 18 28-31 * *"
    return None


async def execute_scheduled_task(task: dict):
    try:
        project_ids = task["project_ids"]
        template_id = task["template_id"]
        task_type = task["type"]
        authors = task.get("authors")

        today = date.today()
        if task_type == "daily":
            start_date = today
            end_date = today
        elif task_type == "weekly":
            start_date = today - timedelta(days=today.weekday())
            end_date = today
        elif task_type == "monthly":
            start_date = today.replace(day=1)
            end_date = today
        else:
            return

        if len(project_ids) == 1:
            # 单项目
            await generate_report(
                project_id=project_ids[0],
                template_id=template_id,
                report_type=task_type,
                start_date=start_date,
                end_date=end_date,
                authors=authors,
            )
        else:
            # 多项目
            await generate_multi_project_report(
                project_ids=project_ids,
                template_id=template_id,
                report_type=task_type,
                start_date=start_date,
                end_date=end_date,
                authors=authors,
            )

        async for db in get_db():
            await db.execute(
                "UPDATE scheduled_tasks SET last_run = CURRENT_TIMESTAMP WHERE id = ?",
                (task["id"],),
            )
            await db.commit()

        print(f"Task {task['name']} executed successfully")

    except Exception as e:
        print(f"Task {task['name']} failed: {str(e)}")


async def add_job(task: dict):
    if not task.get("cron_expression"):
        return

    try:
        parts = task["cron_expression"].split()
        if len(parts) == 5:
            trigger = CronTrigger(
                minute=parts[0],
                hour=parts[1],
                day=parts[2],
                month=parts[3],
                day_of_week=parts[4],
            )
        else:
            return

        scheduler.add_job(
            execute_scheduled_task,
            trigger=trigger,
            args=[task],
            id=f"task_{task['id']}",
            name=task["name"],
            replace_existing=True,
        )
    except Exception as e:
        print(f"Failed to add job for task {task['name']}: {str(e)}")


async def remove_job(task_id: int):
    try:
        scheduler.remove_job(f"task_{task_id}")
    except Exception:
        pass


async def run_job_now(task: dict):
    await execute_scheduled_task(task)


async def start_scheduler():
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM scheduled_tasks WHERE enabled = 1"
        )
        rows = await cursor.fetchall()

        for row in rows:
            task = dict(row)
            task["project_ids"] = json.loads(task["project_ids"]) if task["project_ids"] else []
            task["authors"] = json.loads(task["authors"]) if task["authors"] else []
            if task["cron_expression"]:
                await add_job(task)

    scheduler.start()
    print("Scheduler started")


async def stop_scheduler():
    scheduler.shutdown()
    print("Scheduler stopped")
