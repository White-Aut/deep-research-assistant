from backend.tools import local_rag_search
from backend.graph.state import ResearchState

def local_rag_node(state: ResearchState) -> ResearchState:
    # 合并用户原始课题和搜索关键词进行检索
    search_text = state["user_query"] + " " + " ".join(state["search_queries"])
    rags = local_rag_search(search_text)
    if rags:
        state["collected_resources"].append(f"【本地知识库检索结果】\n{rags}")
        state["internal_status"] = "已检索本地知识库"
    else:
        state["internal_status"] = "本地知识库为空，跳过"
    return state