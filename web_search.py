# import requests
# from bs4 import BeautifulSoup
# import urllib.parse
#
#
# def get_web_search_results(query, max_results=3):
#     """
#     专为国内网络环境优化的纯手写 Bing 搜索直连爬虫
#     不依赖海外 API，直接爬取公开搜索结果
#     """
#     try:
#         # 伪装成真实的浏览器，防止被微软反爬虫拦截
#         headers = {
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
#             "Accept-Language": "zh-CN,zh;q=0.9"
#         }
#
#         # 将搜索词转码并接入国内可访问的必应搜索
#         url = f"https://cn.bing.com/search?q={urllib.parse.quote(query)}"
#
#         # 设置 8 秒超时，发起真实网络请求
#         response = requests.get(url, headers=headers, timeout=8)
#         response.raise_for_status()
#
#         # 使用 BeautifulSoup 解析网页结构
#         soup = BeautifulSoup(response.text, 'html.parser')
#         results = []
#
#         # 提取搜索结果列表中的标题和摘要（针对必应当前的网页结构）
#         for item in soup.find_all('li', class_='b_algo'):
#             title_tag = item.find('h2')
#             # 兼容两种摘要标签的抓取
#             desc_tag = item.find('div', class_='b_caption') or item.find('p')
#
#             if title_tag and desc_tag:
#                 title = title_tag.text.strip()
#                 desc = desc_tag.text.strip()
#                 link = title_tag.find('a')['href'] if title_tag.find('a') else ""
#
#                 results.append(f"【标题】: {title}\n【摘要】: {desc}\n【链接】: {link}")
#
#                 # 够了就停，避免信息量过载
#                 if len(results) >= max_results:
#                     break
#
#         if not results:
#             return "未能从网络获取有效摘要，请基于固有常识推演。"
#
#         return "\n\n".join(results)
#
#     except Exception as e:
#         return f"⚠️ 搜索底层网络异常，请基于已有知识库推演。错误代码：{str(e)}"