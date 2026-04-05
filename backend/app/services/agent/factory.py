import os
import json
import logging
from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import BaseTool

logger = logging.getLogger(__name__)


def get_llm(config: Dict[str, Any]) -> ChatOpenAI:
    """创建 LLM 实例"""
    return ChatOpenAI(
        model=config.get("model_name", "gpt-4"),
        api_key=config.get("api_key"),
        base_url=config.get("base_url"),
        temperature=config.get("temperature", 0.7),
        max_tokens=config.get("max_tokens", 2000),
    )


def create_agent(
    llm_config: Dict[str, Any],
    tools: List[BaseTool],
    system_message: Optional[str] = None,
) -> AgentExecutor:
    """创建 LangChain Agent"""

    if system_message is None:
        system_message = """你是一个智能助手，可以调用各种工具来完成任务。
当你需要执行特定操作时，使用提供的工具。
请根据用户的需求自主决定使用哪些工具。"""

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_message),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    llm = get_llm(llm_config)

    agent = create_openai_functions_agent(llm, tools, prompt)

    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
    )

    return executor


async def run_agent(
    executor: AgentExecutor,
    input_text: str,
    chat_history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """运行 Agent 并返回结果"""

    try:
        inputs = {"input": input_text}
        if chat_history:
            inputs["chat_history"] = chat_history

        result = executor.invoke(inputs)

        return {
            "success": True,
            "output": result.get("output", ""),
            "intermediate_steps": [
                {
                    "tool": step[0].tool_name,
                    "tool_input": str(step[0].tool_input),
                    "log": step[1],
                }
                for step in result.get("intermediate_steps", [])
            ],
        }
    except Exception as e:
        logger.error(f"Agent execution error: {e}")
        return {
            "success": False,
            "error": str(e),
            "output": "",
            "intermediate_steps": [],
        }
