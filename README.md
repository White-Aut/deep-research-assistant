# Deep Research Assistant

基于 **LangGraph 多智能体工作流** 的深度研究报告自动生成系统。输入一个课题，AI 自动完成：规划搜索方向 → 网络检索 → 本地知识库查询 → 反思评估 → 撰写 Markdown 报告。

![架构](https://img.shields.io/badge/Python-3.10%2B-blue) 
![框架](https://img.shields.io/badge/FastAPI-0.110%2B-green) 
![LLM](https://img.shields.io/badge/DeepSeek-V4-orange) 
![前端](https://img.shields.io/badge/前端-原生HTML/CSS/JS-lightgrey)

##功能

-  **多智能体协作** — Planner → Searcher → Retriever → Reflector → Writer
-  **网络搜索** — 支持 DuckDuckGo / Tavily 搜索引擎
-  **本地 RAG** — ChromaDB 向量库，支持检索 PDF/Markdown/TXT
-  **反思机制** — 自动评估信息充分性，不足时补充搜索（最多 2 轮）
-  **报告输出** — Markdown 格式，含标题层级、列表、引用角标、参考来源
-  **流式推送** — SSE 实时显示研究进度

##工作流架构

```
用户输入
  │
  ▼
Planner（拆解关键词）
  │
  ▼
Web Searcher（网络搜索）
  │
  ▼
Local Retriever（本地RAG）
  │
  ▼
Reflector（反思评估）
  │  ├─ 信息不足 → 回到 Web Searcher
  │  └─ 信息充分 ↓
  ▼
Writer（生成报告）
```

##技术栈

| 层级 | 技术 |
|---|---|
| 前端 | HTML + CSS + JS, `marked.js` (Markdown 渲染) |
| 后端框架 | FastAPI + Uvicorn, SSE 流式推送 |
| AI 编排 | LangGraph + LangChain |
| LLM | DeepSeek V4 Flash (兼容 OpenAI API) |
| 搜索 | DuckDuckGo (`ddgs`) / Tavily |
| 向量库 | ChromaDB + Sentence-Transformers (`all-MiniLM-L6-v2`) |
| 文档解析 | PyPDF + Unstructured |

##快速开始

### 1. 环境要求

- Python 3.10+
- DeepSeek API Key（[获取地址](https://platform.deepseek.com)）

### 2. 安装依赖

```bash
pip install -r backend/requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入你的 DEEPSEEK_API_KEY
```

### 4. 启动后端

```bash
cd deep-research-assistant
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 打开前端

浏览器打开 `frontend/index.html`，或在 VS Code 中使用 Live Server 打开。

### 6. 开始研究

在输入框输入课题，点击「⚡ 开始深度研究」，等待报告生成。

### （可选）构建本地知识库

```bash
# 将 PDF/Markdown/TXT 放入 data/ 目录
python backend/rag/build_kb.py
```

##项目结构

```
deep-research-assistant/
├── backend/
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 配置项
│   ├── requirements.txt        # 依赖清单
│   ├── agents/                 # 智能体节点
│   │   ├── planner.py          # 规划器
│   │   ├── web_searcher.py     # 搜索器
│   │   ├── local_retriever.py  # 本地检索器
│   │   ├── reflector.py        # 反思器
│   │   └── writer.py           # 写作器
│   ├── graph/                  # 工作流编排
│   │   ├── state.py            # 状态定义
│   │   └── workflow.py         # DAG 工作流
│   ├── rag/                    # 知识库模块
│   │   ├── loader.py           # 文档加载
│   │   ├── build_kb.py         # 向量库构建
│   │   └── chroma_db/          # Chroma 数据
│   └── tools/                  # 工具层
│       ├── search_tool.py      # 网络搜索
│       └── rag_tool.py         # 向量检索
├── frontend/                   # 前端
│   ├── index.html
│   ├── style.css
│   └── app.js
└── data/                       # 私有数据
    ├── markdown/
    ├── pdfs/
    └── txt/
```

##License

MIT
