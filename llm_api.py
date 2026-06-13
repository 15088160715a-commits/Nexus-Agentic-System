# --- START OF FILE llm_api.py ---

import os
import json
import re
from openai import OpenAI
from dotenv import load_dotenv
from agent_tools import TOOLS_SCHEMA, handle_tool_call

load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")
client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

# ================= 模型配置区 =================
# 在这里填入你想使用的最好模型！
# 官方 API 推荐填写："deepseek-chat" (即 V3，完美支持工具调用)
# 第三方代理（如硅基流动）推荐填写："deepseek-ai/DeepSeek-V3"
BEST_MODEL_NAME = "deepseek-v4-pro"


# ============================================

def call_deepseek_chat(messages, expect_json=False):
    """基础接口：用于前台意图识别与最终执行官总结"""
    try:
        kwargs = {
            "model": BEST_MODEL_NAME,  # <--- 使用了顶部配置的模型
            "messages": messages,
            "temperature": 0.6,
            "max_tokens": 1500
        }
        if expect_json:
            kwargs["response_format"] = {"type": "json_object"}

        response = client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content

        if expect_json:
            # 暴力清洗大模型可能返回的 Markdown 标记
            cleaned = content.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            elif cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()

            try:
                return json.loads(cleaned)
            except json.JSONDecodeError:
                # 即使解析失败，也强制返回一个合法的字典，防止系统崩溃
                return {"status": "incomplete", "reply": "管家脑瓜子嗡嗡的，没理解对格式，请换个简单的说法再试一次~",
                        "search_query": ""}

        return content
    except Exception as e:
        if expect_json:
            return {"status": "error", "reply": f"系统错误: {str(e)}"}
        return f"⚠️ 系统错误: {str(e)}"


def call_deepseek_agentic(system_prompt, user_content, ui_status=None):
    """
    🔥 Agentic 高级接口：支持模型自主调用工具，带页面动画反馈！
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content}
    ]

    for _ in range(5):
        response = client.chat.completions.create(
            model=BEST_MODEL_NAME,  # <--- 使用了顶部配置的模型
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
            temperature=0.6,
            max_tokens=1500
        )

        message = response.choices[0].message

        if not message.tool_calls:
            return message.content

        message_dict = {"role": message.role, "content": message.content or ""}
        message_dict["tool_calls"] = [
            {"id": tc.id, "type": tc.type, "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
            for tc in message.tool_calls
        ]
        messages.append(message_dict)

        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments)
            except:
                args = {}

            if ui_status:
                if func_name == "web_search":
                    ui_status.markdown(f"**🔍 查阅资料:** `{args.get('query')}`")
                elif func_name == "calculator":
                    ui_status.markdown(f"**🧮 进行计算:** `{args.get('expression')}`")

            result = handle_tool_call(func_name, args)

            if ui_status:
                ui_status.markdown(f"> *获得情报:* `{str(result)[:100]}...`")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    return "⚠️ 专家思考过度陷入了死循环，强制终止了分析。"