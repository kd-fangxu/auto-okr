"""
A8 工时系统 API
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import logging

from app.models.database import get_db
from app.services.ai_service import generate_content
from app.services.a8_service import (
    A8Config,
    A8Client,
    A8LoginUtils,
    DEFAULT_A8_RIGHT_ID,
    DEFAULT_SUBMIT_FLOW_OPTIONS,
    load_a8_config,
    save_a8_config,
)
from app.services.a8_auto_fill_agent import (
    detect_missing_workdays,
    auto_fill_missing_workdays,
    WorkHourItem,
)


router = APIRouter()
logger = logging.getLogger(__name__)


# ============== Request/Response Models ==============


class A8ConfigRequest(BaseModel):
    url: str = "http://pp.bosssoft.com.cn:28101"
    username: str
    password: str
    auto_approve: bool = False
    auto_ignore_push_warning: bool = False
    browser_cookie: str = ""  # 浏览器cookie，用于绕过脚本登录限制
    right_id: str = DEFAULT_A8_RIGHT_ID
    process_term_type: str = DEFAULT_SUBMIT_FLOW_OPTIONS["process_term_type"]
    process_term_type_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["process_term_type_text"]
    important_level: str = DEFAULT_SUBMIT_FLOW_OPTIONS["important_level"]
    important_level_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["important_level_text"]
    deadline_template: str = DEFAULT_SUBMIT_FLOW_OPTIONS["deadline_template"]
    deadline_template_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["deadline_template_text"]
    col_pigeonhole: str = DEFAULT_SUBMIT_FLOW_OPTIONS["col_pigeonhole"]
    col_pigeonhole_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["col_pigeonhole_text"]
    advance_remind: str = DEFAULT_SUBMIT_FLOW_OPTIONS["advance_remind"]
    advance_remind_text: str = DEFAULT_SUBMIT_FLOW_OPTIONS["advance_remind_text"]
    remind_interval: str = DEFAULT_SUBMIT_FLOW_OPTIONS["remind_interval"]


class A8TestRequest(BaseModel):
    url: str
    username: str
    password: str


class A8SubmitRequest(BaseModel):
    report_ids: List[int]  # 要提交的 report_id 列表
    summary: str  # 工时标题
    template_id: str  # A8 模板 ID（用户提交时选择）
    category_map: Dict[str, str] = {}  # 工作分类到 A8 任务类型的映射
    confirmed: bool = False  # 是否已确认（校验警告时需要）
    save_draft: bool = True  # 兼容字段：后端固定按草稿处理，不再直接发送
    work_items: Optional[List[Dict[str, Any]]] = None  # 前端确认后的工时条目（优先使用）


class A8PreviewRequest(BaseModel):
    report_ids: List[int]
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class A8DraftVerifyRequest(BaseModel):
    content_id: str = ""
    content_data_id: str = ""
    template_id: str = ""
    summary: str = ""
    max_pages: int = 5


class A8AutoFillRequest(BaseModel):
    report_ids: List[int]  # 要补全的报告 ID 列表
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    missing_dates: Optional[List[str]] = None  # 前端传入的缺失工作日列表


class A8WorkHourItem(BaseModel):
    activity_date: str
    job_type: str
    cost_hours: float
    description: str
    jira_job_code: Optional[str] = None


# ============== 配置 API ==============


@router.get("/config")
async def get_a8_config():
    """获取 A8 配置"""
    config = await load_a8_config()
    if not config:
        return {"configured": False, "data": None}

    return {"configured": True, "data": config.model_dump()}


@router.post("/config")
async def save_a8_config_api(config: A8ConfigRequest):
    """保存 A8 配置"""
    config_data = A8Config(**config.model_dump())
    config_data.url = config_data.url.rstrip("/")
    await save_a8_config(config_data)
    return {"message": "A8 配置已保存"}


@router.post("/test")
async def test_a8_connection(request: A8TestRequest):
    """测试 A8 连接"""
    try:
        if request.url.endswith("/"):
            return {"success": False, "message": "A8 服务 URL 末尾不能包含斜杠（/），请去除后重试"}
        client = A8Client(a8_url=request.url)
        cookie = client.test_connection(request.username, request.password)
        return {"success": True, "message": "连接成功"}
    except Exception as e:
        return {"success": False, "message": str(e)}


# ============== 模板 API ==============


@router.get("/templates")
async def get_a8_templates():
    """获取 A8 工时模板列表"""
    config = await load_a8_config()
    if not config or not config.username:
        raise HTTPException(status_code=400, detail="请先配置 A8 用户名和密码")

    try:
        client = A8Client(a8_url=config.url)
        templates = client.get_user_template_list(config.username, config.password)
        return {"success": True, "data": templates}
    except Exception as e:
        return {"success": False, "message": str(e)}


# ============== 预览 API ==============


@router.post("/preview")
async def preview_a8_submit(request: A8PreviewRequest):
    """
    预览工时提交
    返回选中的报告内容（作为 AI 读取的上下文）和缺失工作日列表
    """
    config = await load_a8_config()
    if not config or not config.username:
        raise HTTPException(status_code=400, detail="请先配置 A8 用户名和密码")

    # 获取报告数据
    report_details = await _get_report_details(request.report_ids)

    # 获取报告内容用于 AI 读取
    report_contents = await _build_report_contents(request.report_ids)

    # 获取报告中有提交的日期列表
    existing_dates = list(set(
        d.get("activity_date", "") for d in report_details if d.get("activity_date")
    ))

    # 检测缺失工作日（使用传入的时间范围或从报告推断）
    start_date = request.start_date
    end_date = request.end_date
    if not start_date or not end_date:
        if existing_dates:
            existing_dates.sort()
            start_date = existing_dates[0]
            end_date = existing_dates[-1]

    # 从 A8 获取未填写工日
    missing_dates = []
    missing_dates_error = None
    if start_date and end_date:
        try:
            client = A8Client(a8_url=config.url)
            cookie = A8LoginUtils.login_with_cache(config.username, config.password)
            if not cookie:
                missing_dates_error = "Cookie 为空，登录失败"
            else:
                missing_dates = client.get_unfilled_workdays(cookie, start_date, end_date)
        except Exception as e:
            import traceback
            missing_dates_error = str(e)
            logger.error(f"[preview] 获取未填工时异常: {e}\n{traceback.format_exc()}")

    return {
        "success": True,
        "data": {
            "report_contents": report_contents,
            "existing_dates": existing_dates,
            "missing_dates": missing_dates,
            "missing_dates_error": missing_dates_error,
            "start_date": start_date,
            "end_date": end_date,
        },
    }


# ============== AI 自动补全 API ==============


@router.post("/auto-fill")
async def auto_fill_missing(request: A8AutoFillRequest):
    """
    AI 自动补全缺失工作日
    使用 LangChain Agent 分析报告内容，为缺失工作日生成工时条目
    """
    # 获取报告数据
    report_details = await _get_report_details(request.report_ids)

    if not report_details:
        raise HTTPException(status_code=400, detail="未找到指定的报告")

    # 优先使用前端传入的缺失工作日列表
    missing_dates = request.missing_dates or []

    if not missing_dates:
        # 如果前端没有传入缺失工作日，则检测缺失工作日
        start_date = request.start_date
        end_date = request.end_date

        if not start_date or not end_date:
            # 从已有数据推断
            dates = [
                d.get("activity_date", "") for d in report_details if d.get("activity_date")
            ]
            if dates:
                dates.sort()
                start_date = dates[0]
                end_date = dates[-1]

        existing_dates = []
        if start_date and end_date:
            existing_dates = [
                d.get("activity_date", "") for d in report_details if d.get("activity_date")
            ]
            missing_dates = detect_missing_workdays(start_date, end_date, existing_dates)
        else:
            missing_dates = []

    if not missing_dates:
        return {"success": True, "data": [], "message": "没有缺失工作日"}

    # 获取已有条目作为示例
    existing_items = [
        {
            "activity_date": d.get("activity_date", ""),
            "job_type": d.get("work_category", "开发"),
            "cost_hours": float(d.get("cost_time", 0)),
            "description": d.get("work_content", ""),
        }
        for d in report_details
        if d.get("activity_date")
    ]

    # 构建报告内容摘要
    report_contents = await _build_report_contents(request.report_ids)

    # 获取 LLM 配置
    llm_config = await _get_llm_config()

    # 调用 AI 补全
    try:
        items = await auto_fill_missing_workdays(
            report_contents=report_contents,
            missing_dates=missing_dates,
            existing_items=existing_items,
            llm_config=llm_config,
        )

        return {
            "success": True,
            "data": [item.model_dump() for item in items],
            "missing_dates": missing_dates,
        }
    except Exception as e:
        return {"success": False, "message": str(e), "data": []}


@router.post("/regenerate-item")
async def regenerate_single_item(request: dict):
    """
    重新生成单个工时条目
    根据用户提示词重新生成描述
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import HumanMessage

    report_ids = request.get("report_ids", [])
    item = request.get("item", {})
    prompt = request.get("prompt", "")

    if not item or not item.get("activity_date"):
        raise HTTPException(status_code=400, detail="条目信息不完整")

    # 获取报告内容
    report_contents = await _build_report_contents(report_ids)
    report_text = ""
    for r in report_contents:
        content = r.get("content", "")[:1000]
        report_text += (
            f"【{r.get('type', '报告')}】({r.get('date_range', '')})\n{content}\n"
        )

    # 构建重新生成的 prompt
    regenerate_prompt_text = f"""你是工时助手，需要重新生成一个工时条目的描述。

## 当前条目信息
- 日期：{item.get("activity_date")}
- 任务类型：{item.get("job_type", "开发")}
- 工时：{item.get("cost_hours", 8)}h
- 当前描述：{item.get("description", "")}

## 用户调整要求
{prompt if prompt else "请根据报告内容，重新生成一个更合适的工作描述"}

## 报告内容参考
{report_text}

## 要求
1. 描述必须基于报告内容，不要编造任务号或项目名
2. 使用日常工作语言描述，避免过于正式的表达
3. 工时默认 8 小时
4. 只输出 JSON，格式如下：
```json
{{"activity_date": "{item.get("activity_date")}", "job_type": "{item.get("job_type", "开发")}", "cost_hours": {item.get("cost_hours", 8)}, "description": "新的工作描述"}}
```
"""

    llm_config = await _get_llm_config()

    try:
        llm = ChatOpenAI(
            api_key=llm_config.get("api_key"),
            base_url=llm_config.get("base_url"),
            model=llm_config.get("model_name", "gpt-4"),
            temperature=0.7,
            max_tokens=500,
        )

        response = await llm.ainvoke(regenerate_prompt_text)
        response_text = response.content.strip()

        # 解析 JSON
        import re
        import json

        json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            return {
                "success": True,
                "data": {
                    "activity_date": result.get(
                        "activity_date", item.get("activity_date")
                    ),
                    "job_type": result.get("job_type", item.get("job_type")),
                    "cost_hours": result.get("cost_hours", item.get("cost_hours")),
                    "description": result.get("description", item.get("description")),
                },
            }
        else:
            # 如果解析失败，直接使用响应作为描述
            return {
                "success": True,
                "data": {
                    "activity_date": item.get("activity_date"),
                    "job_type": item.get("job_type"),
                    "cost_hours": item.get("cost_hours"),
                    "description": response_text[:200],
                },
            }
    except Exception as e:
        return {"success": False, "message": str(e), "data": item}


# ============== 提交 API ==============


@router.post("/submit")
async def submit_a8_report(request: A8SubmitRequest):
    """提交工时报告到 A8"""
    # 参数验证
    if not request.report_ids:
        raise HTTPException(status_code=400, detail="report_ids 不能为空")

    if not request.summary:
        raise HTTPException(status_code=400, detail="summary 不能为空")

    config = await load_a8_config()
    if not config or not config.username:
        raise HTTPException(status_code=400, detail="请先配置 A8 用户名和密码")

    if not request.template_id:
        raise HTTPException(status_code=400, detail="请选择 A8 模板")

    submit_source = "report_ids"
    if request.work_items:
        try:
            submit_details = _transform_work_items_for_a8_submit(request.work_items)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        submit_source = "work_items"
    else:
        # 获取报告数据
        report_details = await _get_report_details(request.report_ids)

        if not report_details:
            raise HTTPException(status_code=400, detail="未找到指定的报告")

        # 构建提交数据
        submit_details = _transform_for_a8_submit(report_details, request.category_map)

    if not submit_details:
        raise HTTPException(status_code=400, detail="没有可提交的工时条目")

    # 工时总体内容：优先 AI 生成，失败则回退到前端传入值
    summary_for_submit = await _generate_a8_submit_summary(
        request.report_ids, submit_details, request.summary
    )

    try:
        client = A8Client(
            a8_url=config.url,
            auto_ignore_push_warning=config.auto_ignore_push_warning,
            right_id=config.right_id,
            submit_options={
                "process_term_type": config.process_term_type,
                "process_term_type_text": config.process_term_type_text,
                "important_level": config.important_level,
                "important_level_text": config.important_level_text,
                "deadline_template": config.deadline_template,
                "deadline_template_text": config.deadline_template_text,
                "col_pigeonhole": config.col_pigeonhole,
                "col_pigeonhole_text": config.col_pigeonhole_text,
                "advance_remind": config.advance_remind,
                "advance_remind_text": config.advance_remind_text,
                "remind_interval": config.remind_interval,
            },
        )

        # 产品策略：点击“发送”只推送到 A8 待发，不做正式发送
        forced_save_draft = True

        # 使用 cap4 REST API 提交
        result = client.send_report_cap4(
            username=config.username,
            password=config.password,
            template_id=request.template_id,
            report_detail_list=submit_details,
            report_summary=summary_for_submit,
            category_map=request.category_map,
            save_as_draft=forced_save_draft,
            confirmed=request.confirmed,
            browser_cookie=config.browser_cookie,
        )
        result["summary_used"] = summary_for_submit

        if forced_save_draft and result.get("success"):
            verify_content_id = str(
                result.get("data", {}).get("summary_id", "")
                or result.get("data", {}).get("content_id", "")
                or ""
            )
            verify_result = client.verify_draft_visible(
                username=config.username,
                password=config.password,
                content_id=verify_content_id,
                content_data_id=str(
                    result.get("data", {}).get("content_data_id", "") or ""
                ),
                template_id=request.template_id,
                summary=request.summary,
                browser_cookie=config.browser_cookie,
                max_pages=5,
            )
            result["draft_verify"] = verify_result
            result["mode"] = "wait_send_only"
            result["submit_source"] = submit_source

        # 标记报告为已提交
        await _mark_reports_as_submitted(request.report_ids)

        return result

    except Exception as e:
        import traceback

        error_msg = str(e)
        error_trace = traceback.format_exc()
        # 记录完整错误日志
        import logging

        logging.error(f"A8提交失败: {error_msg}\n{error_trace}")
        # 检查是否是校验警告
        if "需要确认" in error_msg or "3003" in error_msg:
            return {
                "success": False,
                "need_confirm": True,
                "message": error_msg,
            }
        # 返回详细错误信息用于调试
        return {"success": False, "message": error_msg, "detail": error_trace}


@router.post("/save-draft")
async def save_a8_draft(request: A8SubmitRequest):
    """保存 A8 工时草稿"""
    request.save_draft = True
    return await submit_a8_report(request)


@router.post("/verify-draft")
async def verify_a8_draft(request: A8DraftVerifyRequest):
    config = await load_a8_config()
    if not config or not config.username:
        raise HTTPException(status_code=400, detail="请先配置 A8 用户名和密码")
    try:
        client = A8Client(
            a8_url=config.url,
            auto_ignore_push_warning=config.auto_ignore_push_warning,
            right_id=config.right_id,
            submit_options={
                "process_term_type": config.process_term_type,
                "process_term_type_text": config.process_term_type_text,
                "important_level": config.important_level,
                "important_level_text": config.important_level_text,
                "deadline_template": config.deadline_template,
                "deadline_template_text": config.deadline_template_text,
                "col_pigeonhole": config.col_pigeonhole,
                "col_pigeonhole_text": config.col_pigeonhole_text,
                "advance_remind": config.advance_remind,
                "advance_remind_text": config.advance_remind_text,
                "remind_interval": config.remind_interval,
            },
        )
        result = client.verify_draft_visible(
            username=config.username,
            password=config.password,
            content_id=request.content_id,
            content_data_id=request.content_data_id,
            template_id=request.template_id,
            summary=request.summary,
            browser_cookie=config.browser_cookie,
            max_pages=request.max_pages,
        )
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "message": str(e)}


@router.post("/batch-approve")
async def batch_approve_a8():
    """批量审批 A8 工时待办"""
    config = await load_a8_config()
    if not config or not config.username:
        raise HTTPException(status_code=400, detail="请先配置 A8 用户名和密码")

    try:
        client = A8Client(a8_url=config.url)
        cookie = client.test_connection(config.username, config.password)

        from app.services.a8_service import A8TodoUtils

        todo_list = A8TodoUtils.get_user_work_hour_todo_list(cookie)
        A8TodoUtils.batch_approval(todo_list, cookie)

        return {"success": True, "message": f"已审批 {len(todo_list)} 条待办"}

    except Exception as e:
        return {"success": False, "message": str(e)}


# ============== 内部辅助函数 ==============


async def _get_report_details(report_ids: List[int]) -> List[Dict]:
    """获取报告详情"""
    async for db in get_db():
        placeholders = ",".join(["?" for _ in report_ids])
        cursor = await db.execute(
            f"SELECT id, type, start_date, end_date, content, detail FROM reports WHERE id IN ({placeholders})",
            report_ids,
        )
        rows = await cursor.fetchall()

        details = []
        for row in rows:
            try:
                detail = json.loads(row["detail"] or "{}")
                # detail 可能是 dict（报告生成上下文）而不是工时条目列表
                # 检查是否是工时条目列表
                if isinstance(detail, list):
                    details.extend(detail)
                elif isinstance(detail, dict):
                    # 检查是否有 work_items 子字段
                    if "work_items" in detail and isinstance(
                        detail["work_items"], list
                    ):
                        details.extend(detail["work_items"])
                    # 否则将整条报告作为一项处理
                    else:
                        details.append(
                            {
                                "activity_date": row["start_date"] or "",
                                "work_category": row["type"] or "其他",
                                "problem_category": "",
                                "cost_time": 8.0,
                                "work_content": row["content"] or "",
                                "report_id": row["id"],
                            }
                        )
            except Exception:
                pass

        return details


def _merge_report_detail(report_details: List[Dict]) -> List[Dict]:
    """按日期和任务类型聚合工时"""
    from collections import defaultdict

    merged: Dict[str, Dict] = {}

    for item in report_details:
        if not isinstance(item, dict):
            continue
        date_key = item.get("activity_date", "") or ""
        if not date_key:
            continue
        work_cat = item.get("work_category", "") or ""
        problem_cat = item.get("problem_category", "") or ""

        # 默认任务类型
        job_type = work_cat or "开发"
        if problem_cat:
            job_type = problem_cat

        group_key = f"{date_key}|{job_type}"

        if group_key not in merged:
            merged[group_key] = {
                "activity_date": date_key,
                "job_type": job_type,
                "cost_time": 0.0,
                "description": "",
            }

        cost = float(item.get("cost_time", 0))
        merged[group_key]["cost_time"] += cost

        # 合并描述
        jira_code = item.get("jira_job_code", "")
        work_content = item.get("work_content", "")
        desc_parts = []
        if jira_code:
            desc_parts.append(f"[{jira_code}]")
        desc_parts.append(work_content)

        existing_desc = merged[group_key]["description"]
        if existing_desc:
            merged[group_key]["description"] += f"\n; ".join(desc_parts)
        else:
            merged[group_key]["description"] = "; ".join(desc_parts)

    return sorted(merged.values(), key=lambda x: x.get("activity_date", ""))


def _detect_missing_workdays_in_reports(report_details: List[Dict]) -> List[str]:
    """检测报告中缺失的工作日"""
    if not report_details:
        return []

    dates = [
        d.get("activity_date", "") for d in report_details if d.get("activity_date")
    ]
    if not dates:
        return []

    dates.sort()
    start_date = dates[0]
    end_date = dates[-1]

    existing_set = set(dates)

    missing = detect_missing_workdays(start_date, end_date, list(existing_set))
    return missing


async def _build_report_contents(report_ids: List[int]) -> List[Dict]:
    """构建报告内容摘要"""
    async for db in get_db():
        placeholders = ",".join(["?" for _ in report_ids])
        cursor = await db.execute(
            f"SELECT id, type, start_date, end_date, content FROM reports WHERE id IN ({placeholders})",
            report_ids,
        )
        rows = await cursor.fetchall()

        contents = []
        for row in rows:
            contents.append(
                {
                    "type": row["type"] or "报告",
                    "date_range": f"{row['start_date']} ~ {row['end_date']}",
                    "content": row["content"] or "",
                }
            )

        return contents


async def _get_llm_config() -> Dict[str, Any]:
    """获取 LLM 配置"""
    try:
        config = await load_model_config()
        if config:
            return config
    except Exception:
        pass

    # 默认配置
    return {
        "api_key": "",
        "base_url": "",
        "model_name": "gpt-4",
        "temperature": 0.7,
        "max_tokens": 4000,
    }


async def load_model_config() -> Optional[Dict]:
    """从 settings 表加载模型配置"""
    async for db in get_db():
        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", ("model_config",)
        )
        row = await cursor.fetchone()
        if row:
            return json.loads(row["value"])
        return None


def _transform_for_a8_submit(
    report_details: List[Dict], category_map: Dict[str, str]
) -> List[Dict]:
    """转换报告详情为 A8 提交格式"""
    result = []
    for item in report_details:
        work_cat = item.get("work_category", "")
        problem_cat = item.get("problem_category", "")
        map_key = f"{work_cat}-{problem_cat}"

        result.append(
            {
                "activity_date": item.get("activity_date", ""),
                "work_category": work_cat,
                "problem_category": problem_cat,
                "job_type": category_map.get(map_key, "开发"),
                "cost_time": item.get("cost_time", 0),
                "work_content": item.get("work_content", ""),
                "remark": item.get("remark", ""),
                "jira_job_code": item.get("jira_job_code", ""),
                "result": item.get("result", ""),
            }
        )

    return result


async def _generate_a8_submit_summary(
    report_ids: List[int], submit_details: List[Dict[str, Any]], fallback_summary: str
) -> str:
    """根据工时条目和报告内容生成 A8 主表“工时总体内容”"""
    fallback = (fallback_summary or "").strip() or "工时填报"
    try:
        llm_config = await _get_llm_config()
        if not llm_config.get("api_key"):
            return fallback

        report_contents = await _build_report_contents(report_ids)
        report_text = "\n".join(
            [
                f"- {r.get('type', '报告')}（{r.get('date_range', '')}）：{(r.get('content', '') or '')[:280]}"
                for r in report_contents[:5]
            ]
        )
        if not report_text:
            report_text = "- 无"

        item_lines: List[str] = []
        for idx, item in enumerate(submit_details[:20], 1):
            date_text = item.get("activity_date", "")
            job_type = item.get("job_type") or item.get("work_category") or "开发"
            hours = item.get("cost_time", 0)
            desc = (
                item.get("work_content")
                or item.get("description")
                or item.get("remark")
                or ""
            )
            item_lines.append(
                f"{idx}. 日期:{date_text} | 类型:{job_type} | 工时:{hours}h | 内容:{str(desc)[:140]}"
            )
        detail_text = "\n".join(item_lines) if item_lines else "- 无"

        user_prompt = f"""请基于以下信息，生成可直接写入 A8 工时主表 field0004 的“工时总体内容”。

要求：
1. 使用中文，120~220字；
2. 总结主要工作与结果，不要逐条罗列；
3. 不要输出 Markdown、标题、序号、引号，只输出一段纯文本；
4. 不要编造未出现的项目名、任务号或成果。

报告摘要：
{report_text}

工时条目：
{detail_text}
"""
        system_prompt = "你是企业工时填报助手，擅长将离散工时条目整合为简洁、真实、可审阅的总体工作描述。"
        content, _ = await generate_content(llm_config, system_prompt, user_prompt)
        summary = (content or "").strip()
        if not summary:
            return fallback
        return summary[:500]
    except Exception as e:
        logger.warning(f"AI 生成 A8 工时总体内容失败，回退默认摘要: {e}")
        return fallback


def _transform_work_items_for_a8_submit(work_items: List[Dict[str, Any]]) -> List[Dict]:
    """将前端确认后的工时条目转换为 A8 提交格式（严格校验日期/工时）"""
    result: List[Dict[str, Any]] = []
    for idx, item in enumerate(work_items):
        activity_date = str(item.get("activity_date", "") or "").strip()
        if not activity_date:
            raise ValueError(f"第{idx + 1}条工时缺少日期，请先修正后再提交")

        try:
            cost_time = float(item.get("cost_time", 0) or 0)
        except Exception:
            raise ValueError(f"第{idx + 1}条工时的工时数格式不正确")
        if cost_time <= 0:
            raise ValueError(f"第{idx + 1}条工时的工时数必须大于0")

        job_type = "开发"
        description = str(item.get("description", "") or "").strip() or "日常工作"
        jira_job_code = str(item.get("jira_job_code", "") or "").strip()

        result.append(
            {
                "activity_date": activity_date,
                "work_category": job_type,
                "problem_category": "",
                "job_type": job_type,
                "cost_time": cost_time,
                "work_content": description,
                "remark": "",
                "jira_job_code": jira_job_code,
                "result": "",
            }
        )
    return result


async def _mark_reports_as_submitted(report_ids: List[int]):
    """标记报告为已提交（可扩展为更新 reports 表的 a8_submitted 字段）"""
    # TODO: 如果 reports 表有 a8_submitted 字段，在这里更新
    pass
