# 🧭 Nexus | Agentic 智能决策智库

基于 DeepSeek V3 与 Streamlit 构建的多智能体 (Multi-Agent) 协同决策系统。

## ✨ 核心特性
- **👔 动态 HR 路由**: 基于用户数字档案与意图，动态匹配 11 大垂直领域专家。
- **⚔️ 圆桌辩论机制 (Debate)**: 专家组进行“独立尽调 -> 交叉质询与反驳”双轮博弈。
- **🛠️ 工具自主调用 (Tool Use)**: 专家自带计算器与网络检索能力，告别“纸上谈兵”。
- **📄 RAG 实体文档解析**: 支持上传 PDF/Word 合同，律师专家自动逐句排雷。
- **🚀 落地闭环**: 一键生成微信谈判话术、执行 SOP 及补充协议。

## 🚀 快速启动
1. 克隆本项目：`git clone https://github.com/15088160715a-commits/Nexus-Agentic-System.git`
2. 安装依赖包：`pip install -r requirements.txt`
3. 配置环境变量：在根目录新建 `.env` 文件，填入 `DEEPSEEK_API_KEY=你的密钥`
4. 启动服务：`streamlit run main.py`

## 🛡️ 架构图解
(User Profile + 意图 + 实体文档) -> [HR 动态选人] -> [多 Agent 查资料+辩论] -> [CEO 总结雷达图] -> [生成落地物料]
