#!/usr/bin/env python3
"""
LangChain Agent 测试脚本

使用方法:
    python scripts/test_agent.py
"""

import os
import sys
import asyncio

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.agent.factory import create_agent, run_agent
from app.services.agent.git_tool import (
    get_git_tools,
    get_git_commits,
    get_git_branches,
    get_git_status,
)


def test_git_tools():
    """测试 Git Tools"""
    print("\n=== 测试 Git Tools ===\n")

    repo_path = os.getcwd()

    print(f"测试仓库: {repo_path}")

    print("\n1. 获取提交记录:")
    result = get_git_commits(repo_path, 3)
    print(result[:500] if len(result) > 500 else result)

    print("\n2. 获取分支列表:")
    result = get_git_branches(repo_path)
    print(result)

    print("\n3. 获取仓库状态:")
    result = get_git_status(repo_path)
    print(result)

    print("\n✓ Git Tools 测试完成")


async def test_agent():
    """测试 LangChain Agent"""
    print("\n=== 测试 LangChain Agent ===\n")

    llm_config = {
        "model_name": os.getenv("LLM_MODEL", "gpt-4"),
        "api_key": os.getenv("OPENAI_API_KEY", ""),
        "base_url": os.getenv("OPENAI_BASE_URL", ""),
        "temperature": 0.7,
    }

    if not llm_config["api_key"]:
        print("警告: 未设置 OPENAI_API_KEY，跳过 Agent 测试")
        return

    tools = get_git_tools()

    print(f"可用 Tools: {[t.name for t in tools]}")

    agent = create_agent(llm_config, tools)

    result = await run_agent(agent, "获取当前仓库最近3条提交记录")

    print(f"\n执行结果:")
    print(f"Success: {result.get('success')}")
    print(f"Output: {result.get('output', '')[:500]}")

    if result.get("intermediate_steps"):
        print(f"\n中间步骤:")
        for step in result["intermediate_steps"]:
            print(f"  - {step['tool']}: {step['tool_input']}")

    print("\n✓ Agent 测试完成")


def main():
    print("=" * 50)
    print("LangChain Agent 测试")
    print("=" * 50)

    test_git_tools()

    asyncio.run(test_agent())

    print("\n" + "=" * 50)
    print("所有测试完成!")
    print("=" * 50)


if __name__ == "__main__":
    main()
