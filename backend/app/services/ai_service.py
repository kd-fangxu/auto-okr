import asyncio
import re
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


def clean_prompt(text: str) -> str:
    """清理 prompt 中可能导致问题的内容"""
    # 移除 markdown 图片语法
    text = re.sub(r'!\[.*?\]\(.*?\)', '[图片已移除]', text)
    # 移除 base64 图片数据
    text = re.sub(r'data:image/[^;]+;base64,[A-Za-z0-9+/=]+', '[图片数据已移除]', text)
    # 移除包含图片相关关键词的文件名（更激进的清理）
    text = re.sub(r'[\w\-./\\]*?(image|img|photo|pic|screenshot|screen)[\w\-./\\]*?\.(png|jpg|jpeg|gif|bmp|svg|webp|ico)\b', '[图片文件已移除]', text, flags=re.IGNORECASE)
    # 移除常见的图片文件引用
    text = re.sub(r'\S*\.(png|jpg|jpeg|gif|bmp|svg|webp|ico)\b', '[文件引用已移除]', text, flags=re.IGNORECASE)
    # 移除可能被误认为图片的 URL
    text = re.sub(r'https?://\S+', '[链接已移除]', text)
    # 移除 markdown 链接中可能包含图片的内容
    text = re.sub(r'\[.*?\]\(.*?\.(png|jpg|jpeg|gif|bmp|svg|webp).*?\)', '[链接已移除]', text, flags=re.IGNORECASE)
    # 限制长度避免 token 过多
    if len(text) > 50000:
        text = text[:50000] + "\n\n... (内容已截断)"
    return text


def create_log_entry(step: str, status: str, message: str, data: Any = None) -> dict:
    """创建日志条目"""
    return {
        "timestamp": datetime.now().isoformat(),
        "step": step,
        "status": status,
        "message": message,
        "data": data,
    }


async def test_connection(config: Dict[str, Any]) -> str:
    try:
        import openai

        client = openai.OpenAI(
            api_key=config.get("api_key"),
            base_url=config.get("base_url"),
        )

        response = await asyncio.to_thread(
            client.chat.completions.create,
            model=config.get("model_name", "gpt-3.5-turbo"),
            messages=[{"role": "user", "content": "Say hello in one sentence."}],
            max_tokens=100,
            temperature=config.get("temperature", 0.7),
        )

        return response.choices[0].message.content
    except Exception as e:
        raise Exception(f"Failed to connect to AI model: {str(e)}")


async def generate_content(
    config: Dict[str, Any],
    system_prompt: str,
    user_prompt: str,
) -> tuple[str, list[dict]]:
    """生成内容并返回结果和日志"""
    logs = []
    
    try:
        import openai

        logs.append(create_log_entry("初始化", "info", f"使用模型: {config.get('model_name')}"))
        
        client = openai.OpenAI(
            api_key=config.get("api_key"),
            base_url=config.get("base_url"),
        )

        # 清理 prompt
        original_user_prompt_len = len(user_prompt)
        system_prompt = clean_prompt(system_prompt)
        user_prompt = clean_prompt(user_prompt)
        
        if len(user_prompt) != original_user_prompt_len:
            logs.append(create_log_entry("清理", "warning", f"Prompt 已清理 ({original_user_prompt_len} -> {len(user_prompt)} 字符)"))
        else:
            logs.append(create_log_entry("清理", "info", "Prompt 无需清理"))

        logs.append(create_log_entry("请求", "info", "正在调用 AI 模型..."))
        logs.append(create_log_entry("请求详情", "info", f"System Prompt 长度: {len(system_prompt)}, User Prompt 长度: {len(user_prompt)}"))

        response = await asyncio.to_thread(
            client.chat.completions.create,
            model=config.get("model_name", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=config.get("max_tokens", 2000),
            temperature=config.get("temperature", 0.7),
        )

        content = response.choices[0].message.content
        if not content:
            logs.append(create_log_entry("响应", "error", "AI 返回空内容"))
            raise Exception("AI model returned empty response")
        
        # 记录 token 使用情况
        if hasattr(response, 'usage') and response.usage:
            logs.append(create_log_entry("响应", "success", f"生成完成，Token 使用: {response.usage.total_tokens}"))
        else:
            logs.append(create_log_entry("响应", "success", f"生成完成，内容长度: {len(content)} 字符"))
        
        return content, logs
        
    except openai.APIError as e:
        logs.append(create_log_entry("错误", "error", f"API 错误: {str(e)}"))
        raise Exception(f"AI API Error: {str(e)}")
    except Exception as e:
        error_msg = str(e)
        logs.append(create_log_entry("错误", "error", f"生成失败: {error_msg}"))
        raise Exception(f"Failed to generate content: {error_msg}")
