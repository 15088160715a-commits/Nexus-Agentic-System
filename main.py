# --- START OF FILE main.py ---

import streamlit as st
import time
import pandas as pd
import plotly.express as px
from prompts import INTERVIEWER_PROMPT, EXPERT_POOL, HR_PROMPT, SUMMARY_PROMPT
from llm_api import call_deepseek_chat, call_deepseek_agentic
from file_parser import extract_text_from_file

# ================= 1. 全局配置 & 专属头像库 =================
st.set_page_config(page_title="Nexus | 智能决策智库", page_icon="💠", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .premium-title {
        background: -webkit-linear-gradient(45deg, #E2E2B6, #028391);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 900;
        margin-bottom: 0px;
        padding-bottom: 0px;
    }
    .premium-subtitle {
        color: #8892B0;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 300;
    }

    .expert-card {
        background-color: #1E1E24;
        border-left: 4px solid #028391;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    .stStatusWidget {
        border: 1px solid #2E303E !important;
        border-radius: 8px !important;
    }

    .artifact-box {
        background-color: #1A202C;
        border: 1px solid #4A5568;
        border-radius: 8px;
        padding: 20px;
        margin-top: 15px;
        border-left: 5px solid #E2E2B6;
    }
    </style>
""", unsafe_allow_html=True)

AVATAR_MAP = {
    "HR总监": "🧠", "CEO": "👑", "前台": "🛎️",
    "AI-1 (财务)": "💵", "AI-2 (法律)": "⚖️", "AI-3 (风控)": "🛡️",
    "AI-4 (毒舌)": "🗡️", "AI-5 (极客)": "💡", "AI-6 (战略)": "🔭",
    "AI-7 (心理)": "🛋️", "AI-8 (房产)": "🏢", "AI-9 (医疗)": "🩺",
    "AI-10 (职场)": "👔", "AI-11 (情感)": "❤️"
}

# ================= 2. 侧边栏：数字档案设置区 =================
with st.sidebar:
    st.markdown("### 👤 客户特征提取")
    age = st.selectbox("年龄段", ["20岁以下", "21-26岁", "27-35岁", "35岁以上"], index=1)
    financial = st.selectbox("资产状况",
                             ["现金充足，财富自由", "收支平衡，略有结余", "房贷车贷，现金流紧绷", "负债/月光/吃土中"],
                             index=1)
    risk = st.select_slider("风险容忍度", options=["极度保守", "稳健求胜", "敢于冒险", "亡命之徒"], value="稳健求胜")
    extra_info = st.text_input("个性化标签 (选填)", "单身独居，轻微社恐")

    st.session_state.user_profile = f"年龄段: {age} | 资产状况: {financial} | 风险容忍度: {risk} | 个性化标签: {extra_info}"
    st.divider()

    st.markdown("### 🏢 Nexus 智库矩阵")
    st.caption("系统将基于您的需求，自动调度以下垂直领域合伙人：")
    for expert in EXPERT_POOL.keys():
        st.markdown(f"<span style='color:#A0AEC0; font-size:0.9rem;'>▪ {expert}</span>", unsafe_allow_html=True)

# ================= 3. 状态与主界面 =================
if "phase" not in st.session_state: st.session_state.phase = "interview"
if "chat_history" not in st.session_state: st.session_state.chat_history = []
if "final_query" not in st.session_state: st.session_state.final_query = ""
if "doc_content" not in st.session_state: st.session_state.doc_content = ""
if "analysis_log" not in st.session_state: st.session_state.analysis_log = ""
if "final_report" not in st.session_state: st.session_state.final_report = ""
if "radar_fig" not in st.session_state: st.session_state.radar_fig = None
if "selected_experts" not in st.session_state: st.session_state.selected_experts = []
if "action_artifact" not in st.session_state: st.session_state.action_artifact = ""

st.markdown('<h1 class="premium-title">NEXUS · 智囊局</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="premium-subtitle">输入您的决策构想或上传相关协议，系统将自动调度多维专家矩阵，通过交叉辩论生成终局白皮书。</p>',
    unsafe_allow_html=True)

# ================= 4. 阶段一：案件立项与材料收集 =================
if st.session_state.phase == "interview":
    for msg in st.session_state.chat_history:
        avatar_icon = "👤" if msg["role"] == "user" else AVATAR_MAP["前台"]
        with st.chat_message(msg["role"], avatar=avatar_icon):
            st.write(msg["content"])

    uploaded_file = st.file_uploader("📎 附加材料：支持上传合同、行程单、体检报告等实体扫描件 (PDF/Word/TXT)",
                                     type=['pdf', 'docx', 'txt'])
    user_input = st.chat_input("简述您的决策计划，例如：打算用20万首付在燕郊买套二手房...")

    if user_input:
        if uploaded_file and not st.session_state.doc_content:
            st.session_state.doc_content = extract_text_from_file(uploaded_file)

        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="👤"):
            st.write(user_input)

        with st.chat_message("assistant", avatar=AVATAR_MAP["前台"]):
            with st.spinner("立项中，提取关键维度..."):
                system_instruction = f"{INTERVIEWER_PROMPT}\n\n【用户数字档案】\n{st.session_state.user_profile}"

                if st.session_state.doc_content:
                    preview = st.session_state.doc_content[:1000]
                    system_instruction += f"\n\n【⚠️ 用户已上传文档，前缀如下：\n{preview}\n\n直接输出 status: complete 启动 HR 分配！】"

                api_messages = [{"role": "system", "content": system_instruction}]
                api_messages.extend(st.session_state.chat_history)

                response_json = call_deepseek_chat(api_messages, expect_json=True)

                if isinstance(response_json, dict):
                    ai_reply = response_json.get("reply", "立项完毕，即将组建专项董事会。")
                    status_val = response_json.get("status", "incomplete")
                    query_val = response_json.get("search_query", user_input)
                else:
                    ai_reply = "系统接收完毕，启动评估。"
                    status_val = "complete"
                    query_val = user_input

                st.write(ai_reply)
                st.session_state.chat_history.append({"role": "assistant", "content": ai_reply})

                if status_val == "complete":
                    st.session_state.final_query = query_val
                    st.session_state.phase = "hr_routing"
                    time.sleep(1)
                    st.rerun()

# ================= 5. 阶段二：动态调度与闭门会议 =================
if st.session_state.phase in ["hr_routing", "analysis", "done"]:

    # ---------------- 5.1 HR 调度展示 ----------------
    if st.session_state.phase == "hr_routing":
        st.markdown("### 📋 专项董事会组建")
        with st.chat_message("assistant", avatar=AVATAR_MAP["HR总监"]):
            with st.spinner("系统资源匹配中..."):
                hr_input = f"档案：{st.session_state.user_profile}\n需求：{st.session_state.final_query}\n"
                if st.session_state.doc_content:
                    hr_input += f"附件：{st.session_state.doc_content[:500]}..."

                hr_json = call_deepseek_chat(
                    [{"role": "system", "content": HR_PROMPT}, {"role": "user", "content": hr_input}], expect_json=True)

                raw_selected = hr_json.get("selected", ["AI-1 (财务)", "AI-2 (法律)", "AI-3 (风控)"]) if isinstance(
                    hr_json, dict) else ["AI-1 (财务)", "AI-2 (法律)"]
                reason = hr_json.get("reason", "标准风险评估小组。") if isinstance(hr_json, dict) else "调度完成"

                safe_selected = []
                for item in raw_selected:
                    for key in EXPERT_POOL.keys():
                        if item in key or key in item:
                            if key not in safe_selected: safe_selected.append(key)
                if not safe_selected: safe_selected = ["AI-1 (财务)", "AI-2 (法律)", "AI-3 (风控)"]

                st.session_state.selected_experts = safe_selected

                st.markdown(f"**调度指令**: {reason}")
                cols = st.columns(len(safe_selected))
                for idx, exp in enumerate(safe_selected):
                    with cols[idx]:
                        icon = AVATAR_MAP.get(exp, "🔹")
                        st.markdown(f"""
                        <div class="expert-card">
                            <h2 style="margin:0; font-size:2rem;">{icon}</h2>
                            <strong style="color:#FFF;">{exp.split(' ')[0]}</strong><br>
                            <span style="color:#A0AEC0; font-size:0.8rem;">{exp.split(' ')[1] if len(exp.split(' ')) > 1 else '顾问'}</span>
                        </div>
                        """, unsafe_allow_html=True)

                st.session_state.phase = "analysis"
                time.sleep(2.5)
                st.rerun()

    # ---------------- 5.2 两轮闭门辩论会议 ----------------
    if st.session_state.phase == "analysis":
        st.markdown("### 🎙️ 闭门研判记录")

        base_record = f"【档案】：{st.session_state.user_profile}\n【议题】：{st.session_state.final_query}\n"
        if st.session_state.doc_content: base_record += f"\n【附件原文】：\n{st.session_state.doc_content}\n"

        st.session_state.analysis_log = base_record
        round_1_log = "【一读：尽职调查】\n"

        tab1, tab2 = st.tabs(["Phase 1. 独立背靠背调研", "Phase 2. 交叉质询与反驳"])

        with tab1:
            for expert_name in st.session_state.selected_experts:
                with st.chat_message("assistant", avatar=AVATAR_MAP.get(expert_name, "🤖")):
                    st.write(f"**{expert_name}** | 尽调评估报告")
                    with st.status(f"检索与数据分析...", expanded=False) as status_container:
                        instruction = f"\n\n【指令】：第一轮发言。作为{expert_name}，基于上方证据给出专业判断。允许调用工具搜索或计算，最多2次。禁止空话。"
                        response = call_deepseek_agentic(EXPERT_POOL[expert_name], base_record + instruction,
                                                         ui_status=status_container)
                        status_container.update(label="数据模型运算完毕", state="complete")

                    st.markdown(response)
                    round_1_log += f"\n[{expert_name}]: {response}\n"
                    time.sleep(1)

        st.session_state.analysis_log += round_1_log
        round_2_log = "\n【二读：交叉质询】\n"

        with tab2:
            for expert_name in st.session_state.selected_experts:
                with st.chat_message("assistant", avatar=AVATAR_MAP.get(expert_name, "🤖")):
                    st.write(f"**{expert_name}** | 交叉火力网")
                    with st.status(f"漏洞扫描与逻辑重构...", expanded=False) as status_container:
                        instruction = f"\n\n【指令】：第二轮辩论。第一轮记录：\n{round_1_log}\n挑出他人漏洞进行强烈反驳，或吸收优点修正。明确@对方。"
                        response = call_deepseek_agentic(EXPERT_POOL[expert_name], base_record + instruction,
                                                         ui_status=status_container)
                        status_container.update(label="反驳逻辑构建完毕", state="complete")

                    st.markdown(response)
                    round_2_log += f"\n[{expert_name}]: {response}\n"
                    time.sleep(1)

        st.session_state.analysis_log += round_2_log

        # ---------------- 5.3 终局白皮书生成 ----------------
        st.divider()
        st.markdown("### 📄 执行白皮书")
        with st.chat_message("assistant", avatar=AVATAR_MAP["CEO"]):
            st.write("首席执行官汇总最终决议：")
            final_json = call_deepseek_chat([{"role": "system", "content": SUMMARY_PROMPT},
                                             {"role": "user", "content": st.session_state.analysis_log}],
                                            expect_json=True)

            if isinstance(final_json, dict) and "report" in final_json and "scores" in final_json:
                st.markdown(final_json["report"])

                df = pd.DataFrame(dict(r=list(final_json["scores"].values()), theta=list(final_json["scores"].keys())))
                fig = px.line_polar(df, r='r', theta='theta', line_close=True, range_r=[0, 100], template="plotly_dark")
                fig.update_traces(fill='toself', line_color='#028391', fillcolor='rgba(2, 131, 145, 0.5)')
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig, use_container_width=True)

                st.session_state.final_report = final_json["report"]
                st.session_state.radar_fig = fig
            else:
                st.error("执行官生成报告出错，请查看上方记录。")

        st.session_state.phase = "done"
        st.rerun()

    # ---------------- 5.4 落地物料与下载闭环 ----------------
    else:
        st.markdown("### 📄 执行白皮书已封卷")
        if st.session_state.radar_fig:
            st.plotly_chart(st.session_state.radar_fig, use_container_width=True)
        st.markdown(st.session_state.final_report)

        st.divider()
        st.markdown("### 🚀 落地执行协助")
        st.write("不要只停留在理论！请选择需要系统为您自动生成的落地物料：")

        col1, col2, col3 = st.columns(3)
        action_request = None

        with col1:
            if st.button("💬 帮我写谈判/拒绝微信话术", use_container_width=True):
                action_request = "请基于上述决议，为用户代写一段用于发送给对方（中介/老板/对方等）的微信文字话术。要求：高情商但态度强硬，不卑不亢，如果有法律风险直接在话术里施加威慑。"
        with col2:
            if st.button("📅 生成分步操作 SOP 时间线", use_container_width=True):
                action_request = "请基于上述决议，为用户提取出一份极简的《落地操作SOP与时间线》。用 CheckList 的格式，第一步干什么，第二步干什么，清晰明确。"
        with col3:
            if st.button("⚖️ 草拟防坑补充协议条款", use_container_width=True):
                action_request = "请基于上述决议中提到的风险漏洞，用规范的法律术语，为用户草拟 3-5 条可以附在原合同后的《补充协议条款》。"

        if action_request:
            with st.spinner("系统正在为您草拟专属物料..."):
                prompt = f"【背景】：这是智库给出的最终执行白皮书：\n{st.session_state.final_report}\n\n【你的任务】：{action_request}\n请直接输出结果，不要说废话。"
                result = call_deepseek_chat([{"role": "user", "content": prompt}], expect_json=False)
                st.session_state.action_artifact = result
                st.rerun()

        if st.session_state.action_artifact:
            st.markdown(f"""
            <div class="artifact-box">
                <h4 style="margin-top:0; color:#E2E2B6;">✨ 已为您生成专属物料 (请直接复制使用)：</h4>
                <div style="color:#E2E8F0; white-space: pre-wrap;">{st.session_state.action_artifact}</div>
            </div>
            """, unsafe_allow_html=True)

        st.divider()
        if st.button("➕ 发起新的决策项目", use_container_width=True, type="primary"):
            st.session_state.clear()
            st.rerun()