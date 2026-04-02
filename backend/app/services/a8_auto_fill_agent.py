"""
A8 工时智能体 - 自动补全缺失工作日
基于 LangChain Agent 框架实现
"""

import json
import logging
import re
from datetime import date, timedelta
from typing import List, Dict, Any, Optional

from pydantic import BaseModel

logger = logging.getLogger(__name__)


class WorkHourItem(BaseModel):
    """工时条目"""
    activity_date: str  # YYYY-MM-DD
    job_type: str  # 任务类型：开发 / Bug修复 / 需求分析 等
    cost_hours: float  # 工时（小时）
    description: str  # 工作描述


def detect_missing_workdays(
    start_date: str, end_date: str, existing_dates: List[str]
) -> List[str]:
    """
    检测缺失的工作日（周一至周五）

    Args:
        start_date: 起始日期 YYYY-MM-DD
        end_date: 结束日期 YYYY-MM-DD
        existing_dates: 已有数据的日期列表

    Returns:
        缺失的工作日日期列表
    """
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    all_workdays = []
    current = start
    while current <= end:
        # 周一到周五是工作日
        if current.weekday() < 5:
            all_workdays.append(current.isoformat())
        current += timedelta(days=1)

    existing_set = set(existing_dates)
    missing = [d for d in all_workdays if d not in existing_set]
    return missing


def build_auto_fill_prompt(
    report_contents: List[Dict],
    missing_dates: List[str],
    existing_items: List[Dict],
) -> str:
    """
    构建 AI 补全的 Prompt

    Args:
        report_contents: 报告内容列表，每项包含 type、date_range、content
        missing_dates: 缺失的工作日列表
        existing_items: 已有工时条目示例
    """

    # 构建报告内容摘要
    report_summary = []
    for r in report_contents:
        report_type = r.get("type", "报告")
        date_range = r.get("date_range", "")
        content = r.get("content", "")[:2000]  # 限制长度
        report_summary.append(f"【{report_type}】({date_range})\n{content}\n")
    report_text = "\n".join(report_summary)

    # 构建已有条目示例
    existing_summary = []
    for item in existing_items[:5]:
        existing_summary.append(
            f"- {item.get('activity_date')} | {item.get('job_type', '开发')} | "
            f"{item.get('cost_hours', 0)}h | {item.get('description', '')[:100]}"
        )
    existing_text = "\n".join(existing_summary) if existing_summary else "无"

    # 构建缺失日期列表
    missing_text = "\n".join([f"- {d}" for d in missing_dates])

    prompt = f"""你是工时助手，根据以下报告内容，为缺失的工作日生成合理的工时条目。

## 缺失的工作日
{missing_text}

## 报告内容摘要
{report_text}

## 已有工时条目示例（供参考）
{existing_text}

## 要求
1. 根据报告内容，推断每个缺失工作日的工作任务
2. 每条工时条目需要包含：
   - activity_date: 工作日期（YYYY-MM-DD）
   - job_type: 任务类型（开发 / Bug修复 / 需求分析 / 测试 / 代码审查 等）
   - cost_hours: 工时数（小时，0.5 的整数倍，不超过 12 小时）
   - description: 工作描述，包含 Jira Issue Code（如 PROJ-123）和具体工作内容
3. 如果报告内容不足以推断某天的工作，可以根据整体工作模式合理推断
4. 输出格式为 JSON 数组，每项包含上述字段
5. 只输出 JSON，不要有其他文字

## 输出格式
```json
[
  {{"activity_date": "2026-03-25", "job_type": "开发", "cost_hours": 8.0, "description": "[PROJ-123] 完成了用户模块的接口开发"}},
  ...
]
```
"""
    return prompt


def parse_auto_fill_response(response_text: str) -> List[WorkHourItem]:
    """
    解析 AI 返回的 JSON，提取工时条目
    """
    # 尝试提取 JSON 数组
    json_match = re.search(r"\[\s*\{.*\}\s*\]", response_text, re.DOTALL)
    if json_match:
        try:
            items = json.loads(json_match.group())
            return [WorkHourItem(**item) for item in items]
        except Exception as e:
            logger.warning(f"解析 AI 返回 JSON 失败: {e}")

    # 备用解析：尝试从文本中提取
    logger.warning("无法解析 AI 返回的 JSON，尝试备用解析")
    return []


async def auto_fill_missing_workdays(
    report_contents: List[Dict],
    missing_dates: List[str],
    existing_items: List[Dict],
    llm_config: Dict[str, Any],
) -> List[WorkHourItem]:
    """
    使用 LangChain Agent 自动补全缺失工作日的工时条目

    Args:
        report_contents: 报告内容列表
        missing_dates: 缺失的工作日列表
        existing_items: 已有工时条目示例
        llm_config: LLM 配置，包含 api_key、base_url、model_name 等

    Returns:
        补全的工时条目列表
    """
    if not missing_dates:
        return []

    from langchain_openai import ChatOpenAI
    from langchain.prompts import HumanMessagePromptTemplate, SystemMessagePromptTemplate, ChatPromptTemplate
    from langchain.schema import HumanMessage, SystemMessage

    # 构建 prompt
    prompt_text = build_auto_fill_prompt(report_contents, missing_dates, existing_items)

    # 创建 LLM
    llm = ChatOpenAI(
        api_key=llm_config.get("api_key"),
        base_url=llm_config.get("base_url"),
        model=llm_config.get("model_name", "gpt-4"),
        temperature=0.7,
        max_tokens=4000,
    )

    # 调用 LLM
    messages = [
        SystemMessage(content="你是一个专业的工时助手，擅长根据工作报告生成准确的工时条目。"),
        HumanMessage(content=prompt_text),
    ]

    try:
        response = await llm.agenerate([messages])
        response_text = response.generations[0][0].text.strip()

        # 解析响应
        items = parse_auto_fill_response(response_text)

        # 验证日期是否匹配
        missing_set = set(missing_dates)
        result = []
        for item in items:
            if item.activity_date in missing_set:
                result.append(item)
            else:
                logger.warning(f"AI 返回了不在缺失列表中的日期: {item.activity_date}")

        logger.info(f"AI 自动补全了 {len(result)} 条工时条目")
        return result

    except Exception as e:
        logger.error(f"AI 自动补全失败: {e}")
        raise Exception(f"AI 自动补全失败: {e}")
