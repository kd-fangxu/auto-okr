"""
A8 AI 自动补全智能体测试脚本
模拟周报/月报内容，测试 AI 生成缺失工作日工时条目
"""

import asyncio
import json
import sys
import os
sys.path.insert(0, '/Users/gongfangxu/Desktop/work/ai/auto-work/backend')

from app.services.a8_auto_fill_agent import (
    detect_missing_workdays,
    build_auto_fill_prompt,
    parse_auto_fill_response,
    WorkHourItem,
)


async def load_model_config():
    """从 settings 表加载模型配置"""
    import aiosqlite
    from pathlib import Path

    db_path = Path(__file__).parent.parent / "data" / "auto_okr.db"
    if not db_path.exists():
        return None

    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            'SELECT value FROM settings WHERE key = ?', ("model_config",)
        )
        row = await cursor.fetchone()
        if row:
            return json.loads(row["value"])
        return None


# 模拟的周报/月报内容
MOCK_REPORTS = [
    {
        "type": "周报",
        "date_range": "2026-03-24 ~ 2026-03-30",
        "content": """
# 本周工作总结

## 完成的主要任务
1. 完成用户模块的 API 接口开发（PROJ-123）
2. 修复了登录模块的 Session 过期问题（PROJ-456）
3. 进行了代码评审（PROJ-789）

## 解决的问题
- 用户模块在并发情况下数据不一致的问题
- 登录超时后 Token 刷新失败的问题

## 下周计划
- 完成订单模块的开发
- 开始购物车模块的设计

## 技术改进
- 引入了 Redis 缓存，提升接口响应速度 40%
"""
    },
    {
        "type": "周报",
        "date_range": "2026-03-31 ~ 2026-04-06",
        "content": """
# 本周工作总结

## 完成的主要任务
1. 完成了订单模块的数据库设计（PROJ-234）
2. 对接了第三方支付接口（PROJ-567）
3. 编写了订单模块的单元测试

## 解决的问题
- 支付回调地址被防火墙拦截的问题
- 数据库连接池耗尽的问题

## 下周计划
- 完成订单查询功能的开发
- 对接物流接口

## 其他
- 参加了团队技术分享会
"""
    },
]


# 模拟已有的工时条目
MOCK_EXISTING_ITEMS = [
    {"activity_date": "2026-03-25", "job_type": "开发", "cost_hours": 8.0, "description": "[PROJ-123] 用户模块 API 开发"},
    {"activity_date": "2026-03-26", "job_type": "开发", "cost_hours": 6.0, "description": "[PROJ-456] 登录问题修复"},
    {"activity_date": "2026-03-27", "job_type": "代码审查", "cost_hours": 3.0, "description": "[PROJ-789] 代码评审"},
    {"activity_date": "2026-03-28", "job_type": "Bug修复", "cost_hours": 5.0, "description": "[PROJ-456] Session 问题修复"},
    # 缺失：03-31, 04-01, 04-02, 04-03, 04-04（清明节？）, 04-07
]


def test_detect_missing_workdays():
    """测试缺失工作日检测"""
    print("=" * 60)
    print("测试 1: 缺失工作日检测")
    print("=" * 60)

    start_date = "2026-03-25"
    end_date = "2026-04-07"
    existing_dates = [item["activity_date"] for item in MOCK_EXISTING_ITEMS]

    missing = detect_missing_workdays(start_date, end_date, existing_dates)

    print(f"报告日期范围: {start_date} ~ {end_date}")
    print(f"已有工时日期: {existing_dates}")
    print(f"检测到的缺失工作日: {missing}")
    print()

    return missing


def test_build_prompt(reports, missing_dates, existing_items):
    """测试 Prompt 构建"""
    print("=" * 60)
    print("测试 2: Prompt 构建")
    print("=" * 60)

    prompt = build_auto_fill_prompt(reports, missing_dates, existing_items)

    print(f"Prompt 长度: {len(prompt)} 字符")
    print("\n--- Prompt 预览 ---")
    # 只打印前 500 个字符
    print(prompt[:500])
    print("...\n")

    return prompt


async def test_auto_fill(reports, missing_dates, existing_items):
    """测试 AI 自动补全（需要配置 LLM）"""
    print("=" * 60)
    print("测试 3: AI 自动补全")
    print("=" * 60)

    # 加载模型配置
    config = await load_model_config()
    if not config or not config.get("api_key"):
        print("⚠️ 未配置 LLM API Key，跳过 AI 补全测试")
        print("请在设置中配置 AI 模型后再试")
        return None

    try:
        items = await auto_fill_missing_workdays(
            report_contents=reports,
            missing_dates=missing_dates,
            existing_items=existing_items,
            llm_config=config,
        )

        print(f"✅ AI 生成了 {len(items)} 条工时条目:")
        for item in items:
            print(f"  - {item.activity_date} | {item.job_type} | {item.cost_hours}h | {item.description[:50]}...")

        return items

    except Exception as e:
        print(f"❌ AI 补全失败: {e}")
        return None


def test_parse_response():
    """测试响应解析"""
    print("=" * 60)
    print("测试 4: 响应解析")
    print("=" * 60)

    # 模拟 AI 返回的 JSON
    mock_response = '''[
        {"activity_date": "2026-03-31", "job_type": "开发", "cost_hours": 8.0, "description": "[PROJ-234] 订单模块数据库设计"},
        {"activity_date": "2026-04-01", "job_type": "开发", "cost_hours": 6.0, "description": "[PROJ-567] 第三方支付接口对接"},
        {"activity_date": "2026-04-02", "job_type": "开发", "cost_hours": 8.0, "description": "[PROJ-234] 订单模块单元测试编写"},
        {"activity_date": "2026-04-03", "job_type": "会议", "cost_hours": 2.0, "description": "团队技术分享会"},
        {"activity_date": "2026-04-07", "job_type": "开发", "cost_hours": 8.0, "description": "[PROJ-234] 订单查询功能开发"}
    ]'''

    items = parse_auto_fill_response(mock_response)

    print(f"解析出 {len(items)} 条工时条目:")
    for item in items:
        print(f"  - {item.activity_date} | {item.job_type} | {item.cost_hours}h | {item.description}")

    return items


def simulate_auto_fill_result(missing_dates):
    """模拟 AI 补全结果（不调用真实 LLM）"""
    print("=" * 60)
    print("模拟测试: AI 补全结果")
    print("=" * 60)

    # 模拟 AI 根据报告内容生成的结果
    mock_results = [
        {"activity_date": "2026-03-31", "job_type": "开发", "cost_hours": 8.0,
         "description": "[PROJ-234] 完成了订单模块的数据库设计，包括 ER 图绘制和表结构定义"},
        {"activity_date": "2026-04-01", "job_type": "开发", "cost_hours": 6.0,
         "description": "[PROJ-567] 对接第三方支付接口，完成了支付回调接口的开发和联调"},
        {"activity_date": "2026-04-02", "job_type": "测试", "cost_hours": 8.0,
         "description": "[PROJ-234] 编写订单模块的单元测试，覆盖率达到 80%"},
        {"activity_date": "2026-04-03", "job_type": "会议", "cost_hours": 2.0,
         "description": "参加了团队技术分享会，学习了微服务架构设计模式"},
        {"activity_date": "2026-04-07", "job_type": "开发", "cost_hours": 8.0,
         "description": "[PROJ-234] 开始订单查询功能的开发，完成接口设计"},
    ]

    # 只保留在缺失列表中的日期
    missing_set = set(missing_dates)
    filtered = [r for r in mock_results if r["activity_date"] in missing_set]

    items = [WorkHourItem(**r) for r in filtered]

    print(f"✅ 模拟生成了 {len(items)} 条工时条目:")
    print()
    for item in items:
        print(f"  📅 {item.activity_date}")
        print(f"     类型: {item.job_type}")
        print(f"     工时: {item.cost_hours}h")
        print(f"     描述: {item.description}")
        print()

    # 模拟聚合
    print("=" * 60)
    print("聚合汇总")
    print("=" * 60)
    total_hours = sum(item.cost_hours for item in items)
    print(f"总工时: {total_hours}h")
    print(f"条目数: {len(items)}")

    return items


async def main():
    print("\n" + "=" * 60)
    print("A8 AI 自动补全智能体测试")
    print("=" * 60 + "\n")

    # 测试 1: 缺失工作日检测
    missing_dates = test_detect_missing_workdays()

    # 测试 2: Prompt 构建
    test_build_prompt(MOCK_REPORTS, missing_dates, MOCK_EXISTING_ITEMS)

    # 测试 3: AI 自动补全（需要配置 API Key）
    if "--real" in sys.argv:
        await test_auto_fill(MOCK_REPORTS, missing_dates, MOCK_EXISTING_ITEMS)
    else:
        print("=" * 60)
        print("测试 3: AI 自动补全 (跳过，使用 --real 参数启用)")
        print("=" * 60)
        print()

    # 测试 4: 响应解析
    test_parse_response()

    # 模拟测试
    simulate_auto_fill_result(missing_dates)

    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print()
    print("下一步:")
    print("1. 启动后端服务: cd backend && uvicorn app.main:app --reload")
    print("2. 配置 AI 模型（设置页面）")
    print("3. 使用 --real 参数重新测试以启用真实 LLM 调用")


if __name__ == "__main__":
    asyncio.run(main())
