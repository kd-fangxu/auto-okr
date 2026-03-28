import os
import json
import subprocess
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from langchain.tools import BaseTool, Tool
from pydantic import Field

logger = logging.getLogger(__name__)


class MCPTool(BaseTool):
    """MCP 服务 Tool 封装"""

    name: str = Field(description="工具名称")
    description: str = Field(description="工具描述")
    mcp_command: str = Field(description="MCP 服务启动命令")
    mcp_args: list = Field(default_factory=list, description="MCP 服务启动参数")
    mcp_env: dict = Field(default_factory=dict, description="MCP 服务环境变量")

    def _run(self, tool_input: str = "") -> str:
        """执行 MCP 工具调用"""
        try:
            cmd = [self.mcp_command] + self.mcp_args

            result = subprocess.run(
                cmd,
                input=json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "tools/call",
                        "params": {
                            "name": self.name.replace("_", " ").title(),
                            "arguments": json.loads(tool_input) if tool_input else {},
                        },
                    }
                ),
                capture_output=True,
                text=True,
                timeout=30,
                env={**os.environ, **self.mcp_env},
            )

            if result.returncode != 0:
                return f"Error: {result.stderr}"

            return result.stdout

        except subprocess.TimeoutExpired:
            return "Error: Tool execution timeout"
        except Exception as e:
            return f"Error: {str(e)}"


def create_mcp_tool(
    name: str,
    description: str,
    mcp_path: str,
    mcp_env: Optional[Dict[str, str]] = None,
) -> BaseTool:
    """创建 MCP Tool"""

    node_path = os.popen("which node").read().strip() or "node"

    return Tool(
        name=name,
        description=description,
        func=run_mcp_tool(name, mcp_path, mcp_env or {}),
    )


def run_mcp_tool(name: str, mcp_path: str, env: Dict[str, str]):
    """运行 MCP 工具的函数"""

    def _run(tool_input: str = "") -> str:
        try:
            cmd = ["node", mcp_path]

            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env={**os.environ, **env},
                text=True,
            )

            request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": name,
                    "arguments": json.loads(tool_input) if tool_input else {},
                },
            }

            stdout, stderr = process.communicate(input=json.dumps(request), timeout=30)

            if stderr:
                logger.warning(f"MCP stderr: {stderr}")

            return stdout

        except subprocess.TimeoutExpired:
            process.kill()
            return json.dumps({"error": "timeout"})
        except Exception as e:
            return json.dumps({"error": str(e)})

    return _run


def get_mcp_tools_from_config(services_config: list) -> list[BaseTool]:
    """根据配置获取 MCP Tools 列表"""

    tools = []

    for service in services_config:
        name = service.get("name")
        config = service.get("config", {})

        mcp_path = f"{os.getcwd()}/mcp/{name}/dist/index.js"

        if not os.path.exists(mcp_path):
            logger.warning(f"MCP service not found: {mcp_path}")
            continue

        mcp_env = {}
        if config:
            for key, value in config.items():
                mcp_env[key] = value

        tool_name = f"{name}_tool"
        tool_description = service.get("description", f"{name} MCP service")

        tools.append(
            create_mcp_tool(
                name=tool_name,
                description=tool_description,
                mcp_path=mcp_path,
                mcp_env=mcp_env,
            )
        )

    return tools
