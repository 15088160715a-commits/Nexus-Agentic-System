# --- START OF FILE agent_tools.py ---

import requests
from bs4 import BeautifulSoup
import urllib.parse

def execute_web_search(query, max_results=3):
    """专为国内网络环境优化的必应搜索工具"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept-Language": "zh-CN,zh;q=0.9"
        }
        url = f"https://cn.bing.com/search?q={urllib.parse.quote(query)}"
        response = requests.get(url, headers=headers, timeout=8)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        results = []
        for item in soup.find_all('li', class_='b_algo'):
            title_tag = item.find('h2')
            desc_tag = item.find('div', class_='b_caption') or item.find('p')
            if title_tag and desc_tag:
                title = title_tag.text.strip()
                desc = desc_tag.text.strip()
                results.append(f"【标题】: {title}\n【摘要】: {desc}")
                if len(results) >= max_results:
                    break
        if not results:
            return "未能从网络获取有效摘要，请更换关键词。"
        return "\n\n".join(results)
    except Exception as e:
        return f"搜索失败，网络错误：{str(e)}"

def execute_calculator(expression):
    """安全的数学表达式计算器"""
    try:
        # 仅允许数字和基本运算符，防止恶意代码注入
        allowed_chars = "0123456789+-*/(). "
        if not all(c in allowed_chars for c in expression):
            return "计算失败：包含非法字符，仅支持纯数学运算（+-*/）。"
        result = eval(expression)
        return f"计算结果：{result}"
    except Exception as e:
        return f"计算出错：{str(e)}"

# ================= 供大模型（Agent）调用的工具说明书 =================
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "联网搜索工具。当你需要获取最新资讯、市场价格、政策等未知事实时，请调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词，例如 '2024年北京首套房贷利率'"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "计算器工具。当你需要计算贷款月供、预算总额、通勤时间加和等精确数字时，请调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "纯数学表达式，例如 '300000 * (1 + 0.05) / 36'"}
                },
                "required": ["expression"]
            }
        }
    }
]

def handle_tool_call(tool_name, tool_args):
    """工具路由中枢"""
    if tool_name == "web_search":
        return execute_web_search(tool_args.get("query", ""))
    elif tool_name == "calculator":
        return execute_calculator(tool_args.get("expression", ""))
    return "工具调用失败：未找到对应的工具。"