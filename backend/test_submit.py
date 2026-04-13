#!/usr/bin/env python3
"""
测试 A8 提交脚本
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_submit():
    """测试提交工时报告"""
    # 构建请求数据
    payload = {
        "report_ids": [5],
        "summary": "测试工时报告 2026-04-11",
        "template_id": "17757427339820",
        "category_map": {},
        "confirmed": False,
        "save_draft": False
    }

    print("发送 A8 提交请求...")
    print(f"URL: {BASE_URL}/api/a8/submit")
    print(f"Payload: {json.dumps(payload, ensure_ascii=False)}")

    response = requests.post(
        f"{BASE_URL}/api/a8/submit",
        json=payload,
        headers={"Content-Type": "application/json"}
    )

    print(f"\nStatus: {response.status_code}")
    print(f"Response: {response.text}")

    return response.json()

def test_login():
    """测试登录"""
    payload = {
        "username": "58527",
        "password": "Qwaszx123"
    }

    print("测试登录...")
    response = requests.post(
        f"{BASE_URL}/api/a8/login",
        json=payload,
        headers={"Content-Type": "application/json"}
    )

    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")

    return response.json()

def test_templates():
    """测试获取模板列表"""
    print("获取模板列表...")
    response = requests.get(f"{BASE_URL}/api/a8/templates")

    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:500]}")

    return response.json()

def test_direct_submit():
    """直接调用 Python 方法测试"""
    import sys
    sys.path.insert(0, '.')

    from app.services.a8_service import A8Client
    import json

    # 读取报告数据
    import sqlite3
    conn = sqlite3.connect('data/auto_okr.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, detail FROM reports WHERE id=5')
    row = cursor.fetchone()
    conn.close()

    report_id, detail_json = row
    detail = json.loads(detail_json)

    # 提取工时条目
    report_detail_list = []
    for project in detail.get("projects", []):
        project_name = project.get("name", "")
        for commit in project.get("commits", []):
            date = commit.get("date", "")[:10]  # 取日期部分
            message = commit.get("message", "")

            # 简单处理：每一天每个 commit 为一条
            report_detail_list.append({
                "activity_date": date,
                "job_type": "产品前端研发设计与编码",
                "cost_hours": 8.0,
                "description": f"[{project_name}] {message}"
            })

    print(f"提取到 {len(report_detail_list)} 条工时条目")
    if report_detail_list:
        print(f"第一条: {report_detail_list[0]}")

    # 调用 A8 提交
    client = A8Client(a8_url='http://pp.bosssoft.com.cn:28101')

    try:
        result = client.send_report_cap4(
            username='58527',
            password='Qwaszx123',
            template_id='17757427339820',
            report_detail_list=report_detail_list,
            report_summary='测试工时报告 2026-04-11',
            category_map={},
            save_as_draft=False,
            confirmed=False,
            browser_cookie='',
        )
        print(f"\n提交成功: {result}")
    except Exception as e:
        print(f"\n提交失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # test_login()
    # test_templates()
    test_direct_submit()
