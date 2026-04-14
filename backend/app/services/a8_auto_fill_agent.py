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

## 重要要求
1. **描述必须基于报告内容**：工作描述必须严格从上述报告内容中提取，不要编造、臆测或虚构报告中没有提到的任务号、项目名或工作内容
2. **不要编造任务号**：如果报告内容中没有明确的 Jira Issue Code（如 PROJ-123），则不要在描述中添加任务号，直接描述工作内容即可
3. **工时默认 8 小时**：每个工作日的工时默认为 8 小时，除非报告内容明确显示工作量较少
4. **每个缺失日期只能输出 1 条**：严禁同一 `activity_date` 输出多条记录
5. **任务类型固定为开发**：`job_type` 必须为 `开发`
6. **描述要工作日常化**：使用日常工作中的自然语言描述，避免过于正式或模板化的表达

## 工作日常化描述示例
- ✅ "完成用户登录功能开发，修复了 session 过期问题"
- ✅ "和产品对了一下需求，确认了订单流程的改动"
- ✅ "修复了几个线上反馈的 bug，主要是数据加载慢的问题"
- ✅ "写了用户模块的单元测试，覆盖了主要场景"
- ✅ "参加了技术评审会，讨论了新架构方案"
- ❌ "[PROJ-123] 完成了用户模块的接口开发"（不要编造任务号）
- ❌ "执行了系统开发与维护工作"（太正式、太笼统）

## 每条工时条目需要包含
- activity_date: 工作日期（YYYY-MM-DD）
- job_type: 任务类型（开发 / Bug修复 / 需求分析 / 测试 / 代码审查 / 会议 / 文档 等）
- cost_hours: 工时数（小时，默认 8，0.5 的整数倍，不超过 12 小时）
- description: 工作描述，基于报告内容，用日常工作语言描述

## 输出格式
输出格式为 JSON 数组，每项包含上述字段，只输出 JSON，不要有其他文字

## 输出示例
```json
[
  {{"activity_date": "2026-03-25", "job_type": "开发", "cost_hours": 8.0, "description": "完成用户登录功能开发，修复了 session 过期问题"}},
  {{"activity_date": "2026-03-26", "job_type": "测试", "cost_hours": 8.0, "description": "写了用户模块的单元测试，覆盖了主要场景"}}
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


def normalize_auto_fill_items(
    items: List[WorkHourItem], missing_dates: List[str]
) -> List[WorkHourItem]:
    """规范化 AI 结果：按日期最多一条、类型固定开发、工时收敛到合理值"""
    missing_set = set(missing_dates)
    merged_by_date: Dict[str, WorkHourItem] = {}
    for item in items:
        if item.activity_date not in missing_set:
            logger.warning(f"AI 返回了不在缺失列表中的日期: {item.activity_date}")
            continue

        desc = (item.description or "").strip() or "日常工作"
        if item.activity_date not in merged_by_date:
            merged_by_date[item.activity_date] = WorkHourItem(
                activity_date=item.activity_date,
                job_type="开发",
                cost_hours=8.0,
                description=desc,
            )
            continue

        # 同一天重复时合并描述，仍只保留一条
        existed = merged_by_date[item.activity_date]
        if desc and desc not in existed.description:
            existed.description = f"{existed.description}\n; {desc}"

    # 保持缺失日期顺序，便于前端展示
    result: List[WorkHourItem] = []
    for d in missing_dates:
        if d in merged_by_date:
            result.append(merged_by_date[d])
    return result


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
    from langchain_core.prompts import (
        HumanMessagePromptTemplate,
        SystemMessagePromptTemplate,
        ChatPromptTemplate,
    )
    from langchain_core.messages import HumanMessage, SystemMessage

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
    prompt = prompt_text

    try:
        response = await llm.ainvoke(
            "你是一个专业的工时助手，擅长根据工作报告生成准确的工时条目。\n\n" + prompt
        )
        response_text = response.content.strip()

        # 解析响应
        items = parse_auto_fill_response(response_text)

        # 规范化：同一日期最多一条，且任务类型固定“开发”
        result = normalize_auto_fill_items(items, missing_dates)

        logger.info(f"AI 自动补全了 {len(result)} 条工时条目")
        return result

    except Exception as e:
        logger.error(f"AI 自动补全失败: {e}")
        raise Exception(f"AI 自动补全失败: {e}")
