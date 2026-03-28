import aiosqlite
import json
import os
import sys
from pathlib import Path


def get_data_dir():
    """获取数据目录，优先使用环境变量或命令行参数"""
    # 检查命令行参数
    if "--data-dir" in sys.argv:
        idx = sys.argv.index("--data-dir")
        if idx + 1 < len(sys.argv):
            return Path(sys.argv[idx + 1])

    # 检查环境变量
    data_dir = os.environ.get("AUTO_OKR_DATA_DIR")
    if data_dir:
        return Path(data_dir)

    # 默认使用相对路径
    return Path(__file__).parent.parent.parent / "data"


DATA_DIR = get_data_dir()
DB_PATH = DATA_DIR / "auto_okr.db"


async def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                path TEXT NOT NULL,
                git_path TEXT,
                enabled INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                type TEXT NOT NULL,
                prompt TEXT NOT NULL,
                is_default INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                template_id INTEGER,
                type TEXT NOT NULL,
                start_date DATE,
                end_date DATE,
                content TEXT,
                detail TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
                FOREIGN KEY (template_id) REFERENCES templates(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS scheduled_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                cron_expression TEXT,
                project_ids TEXT,
                authors TEXT,
                template_id INTEGER,
                enabled INTEGER DEFAULT 1,
                last_run TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (template_id) REFERENCES templates(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS mcp_services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                display_name TEXT NOT NULL,
                description TEXT,
                enabled INTEGER DEFAULT 1,
                port INTEGER NOT NULL,
                config_schema TEXT,
                config TEXT,
                command TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # 数据库迁移：检查并添加缺失的列
        await migrate_db(db)

        await db.execute("""
            INSERT OR IGNORE INTO templates (name, type, prompt, is_default)
            VALUES 
                ('默认日报', 'daily', '请根据以下Git提交记录，生成一份简洁的工作日报：\n\n项目：{project_name}\n时间范围：{start_date} 至 {end_date}\n\n提交记录：\n{commits}\n\n请用中文总结今天的工作内容，包括完成的任务、解决的问题等。', 1),
                ('默认周报', 'weekly', '请根据以下Git提交记录，生成一份详细的工作周报：\n\n项目：{project_name}\n时间范围：{start_date} 至 {end_date}\n\n提交记录：\n{commits}\n\n请用中文总结本周的工作内容，包括：\n1. 完成的主要任务\n2. 解决的问题\n3. 下周计划\n4. 遇到的困难', 1),
                ('默认月报', 'monthly', '请根据以下Git提交记录，生成一份全面的工作月报：\n\n项目：{project_name}\n时间范围：{start_date} 至 {end_date}\n\n提交记录：\n{commits}\n\n请用中文总结本月的工作内容，包括：\n1. 完成的主要任务和里程碑\n2. 解决的关键问题\n3. 技术改进和优化\n4. 下月计划\n5. 需要的支持和资源', 1)
        """)

        await db.execute("""
            INSERT OR IGNORE INTO mcp_services (name, display_name, description, enabled, port, config_schema)
            VALUES 
                ('jira-sync', 'Jira Sync', '获取 Jira 问题列表和 Torna 接口信息，支持 ping/getServerInfo', 0, 8091, '{"JIRA_API_URL": "string", "JIRA_TOKEN": "string", "TORNA_API_URL": "string", "TORNA_TOKEN": "string"}'),
                ('echo', 'Echo', '测试用 MCP 服务，支持 echo/ping/getServerInfo', 0, 8092, '{}')
        """)

        await db.commit()


async def migrate_db(db):
    """数据库迁移：自动添加缺失的列"""

    # projects 表迁移
    try:
        cursor = await db.execute("PRAGMA table_info(projects)")
        columns = [row[1] for row in await cursor.fetchall()]

        if "git_path" not in columns:
            await db.execute("ALTER TABLE projects ADD COLUMN git_path TEXT")
            print("[Migration] Added 'git_path' column to 'projects' table")
    except Exception as e:
        print(f"[Migration] projects table migration error: {e}")


async def get_db():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        yield db
