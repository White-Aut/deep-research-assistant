from backend.graph.state import ResearchState
from .llm_factory import get_llm

def planner_node(state: ResearchState) -> ResearchState:
    llm = get_llm(state, temperature=0.3)   # 温度低一点，拆解更精准
    query = state["user_query"]
    prompt = f"""你是一位资深研究架构师。请将用户的课题拆解为3-5个具体的搜索关键词。
课题：{query}

请直接输出关键词列表，每行一个，不要序号。"""
    response = llm.invoke(prompt).content
    queries = [q.strip() for q in response.split("\n") if q.strip()][:5]
    if not queries:
        queries = [query]
    state["search_queries"] = queries
    state["internal_status"] = f"规划完成，生成 {len(queries)} 个搜索方向"
    return state