from backend.graph.state import ResearchState
from .llm_factory import get_llm

def writer_node(state: ResearchState) -> ResearchState:
    llm = get_llm(state, temperature=0.7)   # 创意写作温度可以高一点
    resources = "\n\n".join(state["collected_resources"])
    query = state["user_query"]

    prompt = f"""你是一位资深技术作家。请基于以下资料，撰写一篇关于"{query}"的深度研究报告。

要求：
- 使用 Markdown 格式，包含一级/二级标题、列表、引用角标（[1]等）。
- 内容全面、逻辑清晰、专业深入。
- 报告中引用的资料请用 [1]、[2] 等标注，并在文末列出参考来源。

资料：
{resources}

请直接输出报告正文。"""
    report = llm.invoke(prompt).content
    state["draft_report"] = report
    state["final_report"] = report
    state["internal_status"] = "报告撰写完成"
    return state