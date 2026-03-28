import os
import subprocess
import logging
from typing import Optional
from langchain.tools import BaseTool, Tool
from pydantic import Field

logger = logging.getLogger(__name__)


def _run_git_command(repo_path: str, *args) -> str:
    """运行 git 命令"""
    try:
        result = subprocess.run(
            ["git"] + list(args),
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode != 0:
            return f"Error: {result.stderr}"

        return result.stdout.strip()

    except subprocess.TimeoutExpired:
        return "Error: Git command timeout"
    except Exception as e:
        return f"Error: {str(e)}"


def get_git_commits(
    repo_path: str, limit: int = 10, include_merges: bool = False
) -> str:
    """获取 Git 提交记录

    Args:
        repo_path: 仓库路径
        limit: 返回数量限制
        include_merges: 是否包含 merge 提交，默认 False（不包含）
    """
    if not os.path.isdir(repo_path):
        return f"Error: Path {repo_path} is not a directory"

    git_dir = os.path.join(repo_path, ".git")
    if not os.path.exists(git_dir):
        return f"Error: {repo_path} is not a git repository"

    # 构建 git log 命令
    git_args = ["log"]

    # 默认排除 merge 提交（对写周报/日报没有意义）
    if not include_merges:
        git_args.append("--no-merges")

    git_args.extend(
        [
            f"-{limit}",
            "--pretty=format:%h|%s|%an|%ad",
            "--date=iso",
        ]
    )

    output = _run_git_command(repo_path, *git_args)

    if output.startswith("Error"):
        return output

    commits = []
    for line in output.split("\n"):
        if "|" in line:
            parts = line.split("|")
            if len(parts) >= 4:
                commits.append(
                    {
                        "hash": parts[0],
                        "message": parts[1],
                        "author": parts[2],
                        "date": parts[3],
                    }
                )

    if not commits:
        return "No commits found"

    result = "Git Commits:\n"
    for commit in commits:
        result += f"- {commit['hash']}: {commit['message']} ({commit['author']}, {commit['date']})\n"

    return result


def get_git_branches(repo_path: str) -> str:
    """获取 Git 分支列表"""
    if not os.path.isdir(repo_path):
        return f"Error: Path {repo_path} is not a directory"

    git_dir = os.path.join(repo_path, ".git")
    if not os.path.exists(git_dir):
        return f"Error: {repo_path} is not a git repository"

    current = _run_git_command(repo_path, "branch", "--show-current")
    all_branches = _run_git_command(repo_path, "branch", "-a")

    if current.startswith("Error"):
        return current
    if all_branches.startswith("Error"):
        return all_branches

    branches = [
        b.strip().replace("* ", "") for b in all_branches.split("\n") if b.strip()
    ]

    result = f"Current branch: {current}\n\nAll branches:\n"
    for branch in branches:
        marker = " * " if branch == current else "   "
        result += f"{marker}{branch}\n"

    return result


def get_git_status(repo_path: str) -> str:
    """获取 Git 仓库状态"""
    if not os.path.isdir(repo_path):
        return f"Error: Path {repo_path} is not a directory"

    git_dir = os.path.join(repo_path, ".git")
    if not os.path.exists(git_dir):
        return f"Error: {repo_path} is not a git repository"

    status = _run_git_command(repo_path, "status", "--porcelain")

    if status.startswith("Error"):
        return status

    if not status:
        return "Git status: clean (no changes)"

    modified = []
    staged = []
    untracked = []

    for line in status.split("\n"):
        if not line:
            continue

        index_status = line[0] if len(line) > 0 else " "
        worktree_status = line[1] if len(line) > 1 else " "
        filename = line[3:] if len(line) > 3 else ""

        if index_status == "?":
            untracked.append(filename)
        else:
            staged.append(filename)

        if worktree_status == "M":
            modified.append(filename)

    result = "Git Status:\n"

    if staged:
        result += "\nStaged files:\n"
        for f in staged:
            result += f"  + {f}\n"

    if modified:
        result += "\nModified files:\n"
        for f in modified:
            result += f"  M {f}\n"

    if untracked:
        result += "\nUntracked files:\n"
        for f in untracked:
            result += f"  ? {f}\n"

    return result


class GetGitCommitsTool(BaseTool):
    """获取 Git 提交记录的工具"""

    name: str = "get_git_commits"
    description: str = """获取 Git 仓库的提交记录（默认排除 merge 提交）。
输入参数格式: "repo_path limit include_merges"
- repo_path: 仓库路径（可选，默认当前目录）
- limit: 返回数量（可选，默认10）
- include_merges: 是否包含 merge 提交（可选，默认 false，填 true 则包含）
示例: "/path/to/repo 20" 或 "/path/to/repo 10 true" """

    def _run(self, tool_input: str = "") -> str:
        try:
            parts = tool_input.strip().split()
            repo_path = parts[0] if parts else os.getcwd()
            limit = int(parts[1]) if len(parts) > 1 else 10
            include_merges = parts[2].lower() == "true" if len(parts) > 2 else False
            return get_git_commits(repo_path, limit, include_merges)
        except Exception as e:
            return f"Error: {str(e)}"


class GetGitBranchesTool(BaseTool):
    """获取 Git 分支列表的工具"""

    name: str = "get_git_branches"
    description: str = "获取 Git 仓库的分支列表。输入参数: repo_path (仓库路径)"

    def _run(self, tool_input: str = "") -> str:
        try:
            repo_path = tool_input.strip() or os.getcwd()
            return get_git_branches(repo_path)
        except Exception as e:
            return f"Error: {str(e)}"


class GetGitStatusTool(BaseTool):
    """获取 Git 仓库状态的工具"""

    name: str = "get_git_status"
    description: str = "获取 Git 仓库的当前状态。输入参数: repo_path (仓库路径)"

    def _run(self, tool_input: str = "") -> str:
        try:
            repo_path = tool_input.strip() or os.getcwd()
            return get_git_status(repo_path)
        except Exception as e:
            return f"Error: {str(e)}"


def get_git_tools() -> list[BaseTool]:
    """获取所有 Git Tools"""
    return [
        GetGitCommitsTool(),
        GetGitBranchesTool(),
        GetGitStatusTool(),
    ]
