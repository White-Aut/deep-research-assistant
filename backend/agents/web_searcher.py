from backend.tools import web_search
from backend.graph.state import ResearchState

def web_search_node(state: ResearchState) -> ResearchState:
    queries = state["search_queries"]
    all_results = []
    for q in queries[:3]:  # 限制最多3个搜索
        result = web_search(q)
        all_results.append(f"【搜索关键词】{q}\n{result}")
        state["internal_status"] = f"正在搜索：{q}"
    state["collected_resources"] = all_results
    return state