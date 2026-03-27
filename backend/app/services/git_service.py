import subprocess
from datetime import date, datetime
from typing import List, Dict, Any
from pathlib import Path


async def get_commits(
    project_path: str,
    start_date: date,
    end_date: date,
    author: str = None,
) -> List[Dict[str, Any]]:
    path = Path(project_path)
    if not path.exists():
        raise ValueError(f"Project path does not exist: {project_path}")

    git_dir = path / ".git"
    if not git_dir.exists():
        raise ValueError(f"Not a git repository: {project_path}")

    cmd = [
        "git",
        "log",
        "--all",
        "--after",
        start_date.isoformat(),
        "--before",
        (end_date.isoformat() + "T23:59:59"),
        "--pretty=format:%H|%an|%ae|%ai|%s",
        "--no-merges",
    ]

    if author:
        cmd.extend(["--author", author])

    try:
        result = subprocess.run(
            cmd,
            cwd=project_path,
            capture_output=True,
            text=True,
            check=True,
            encoding="utf-8",
        )

        commits = []
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|", 4)
            if len(parts) == 5:
                commits.append(
                    {
                        "hash": parts[0],
                        "author_name": parts[1],
                        "author_email": parts[2],
                        "date": parts[3],
                        "message": parts[4],
                    }
                )

        return commits
    except subprocess.CalledProcessError as e:
        raise Exception(f"Git command failed: {e.stderr}")


async def get_commit_stats(
    project_path: str,
    start_date: date,
    end_date: date,
    author: str = None,
) -> Dict[str, Any]:
    commits = await get_commits(project_path, start_date, end_date, author)

    cmd = [
        "git",
        "diff",
        "--stat",
        f"--after={start_date.isoformat()}",
        f"--before={end_date.isoformat()}T23:59:59",
    ]

    if author:
        cmd.extend(["--author", author])

    try:
        result = subprocess.run(
            cmd,
            cwd=project_path,
            capture_output=True,
            text=True,
            check=True,
            encoding="utf-8",
        )

        lines_added = 0
        lines_removed = 0
        files_changed = 0

        for line in result.stdout.strip().split("\n"):
            if "files changed" in line:
                parts = line.split(",")
                for part in parts:
                    part = part.strip()
                    if "files changed" in part:
                        files_changed = int(part.split()[0])
                    elif "insertions" in part:
                        lines_added = int(part.split()[0])
                    elif "deletions" in part:
                        lines_removed = int(part.split()[0])

        return {
            "total_commits": len(commits),
            "files_changed": files_changed,
            "lines_added": lines_added,
            "lines_removed": lines_removed,
            "commits": commits,
        }
    except subprocess.CalledProcessError:
        return {
            "total_commits": len(commits),
            "files_changed": 0,
            "lines_added": 0,
            "lines_removed": 0,
            "commits": commits,
        }