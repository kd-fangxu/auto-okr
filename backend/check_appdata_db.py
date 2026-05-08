import aiosqlite
import asyncio
import json

async def main():
    db = await aiosqlite.connect(r"C:\Users\fangx\AppData\Roaming\auto-okr\data\auto_okr.db")
    db.row_factory = aiosqlite.Row
    
    # 检查 reports 表
    print("=== reports ===")
    rows = await db.execute_fetchall("SELECT id, title, type, created_at FROM reports")
    for r in rows:
        print(dict(r))
    
    # 检查 settings 表（A8 配置）
    print("\n=== settings (a8) ===")
    rows = await db.execute_fetchall("SELECT key, value FROM settings WHERE key LIKE '%a8%'")
    for r in rows:
        print(f"{r['key']}: {r['value']}")
    
    # 检查 projects 表
    print("\n=== projects ===")
    rows = await db.execute_fetchall("SELECT id, name, path, git_path, enabled FROM projects")
    for r in rows:
        print(dict(r))
    
    await db.close()

asyncio.run(main())
