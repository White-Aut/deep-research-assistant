import json
from backend.graph.state import ResearchState
from backend.config import MAX_REFLECTION_ITERATIONS
from .llm_factory import get_llm

def reflector_node(state: ResearchState) -> ResearchState:
    llm = get_llm(state, temperature=0.0)
    # 限制资料长度，防止超出上下文
    raw_resources = state["collected_resources"]
    max_chars = 8000
    truncated = []
    chars = 0
    for r in raw_resources:
        if chars + len(r) > max_chars:
            truncated.append(r[:max_chars - chars] + "...(截断)")
            break
        truncated.append(r)
        chars += len(r)
    resources = "\n\n".join(truncated)

    query = state["user_query"]
    iterations = state.get("iteration_count", 0) + 1
    state["iteration_count"] = iterations

    prompt = f"""你是一位苛刻的学术审稿人。请审查以下为课题"{query}"搜集的资料，判断是否足以生成一份深度研究报告。

要求：
1. 资料是否覆盖了课题的主要方面？
2. 是否存在信息缺口或矛盾？
3. 如果信息不足，请给出具体的补充搜索方向（1-2个关键词）。

资料：
{resources}

请用 JSON 格式返回，格式如下：
{{
    "sufficient": true/false,
    "feedback": "你的评价",
    "new_search_keywords": ["补充关键词1", "补充关键词2"]
}}
"""
    response = llm.invoke(prompt).content
    try:
        data = json.loads(response)
    except:
        state["need_more_search"] = False
        state["reflection_feedback"] = "无法解析反思结果，假定资料充分。"
        return state

    state["reflection_feedback"] = data.get("feedback", "")
    state["need_more_search"] = not data.get("sufficient", True) and iterations < MAX_REFLECTION_ITERATIONS
    if state["need_more_search"]:
        new_kw = data.get("new_search_keywords", [])
        state["search_queries"] = new_kw
        state["internal_status"] = f"反思：信息不足，补充搜索 {new_kw}"
    else:
        state["internal_status"] = "反思通过，资料充分"
    return state