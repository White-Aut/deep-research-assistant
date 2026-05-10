from langgraph.graph import StateGraph, END
from backend.graph.state import ResearchState
from backend.agents import planner_node, web_search_node, local_rag_node, reflector_node, writer_node
import asyncio

def should_continue(state: ResearchState) -> str:
    if state.get("need_more_search", False):
        return "search_again"
    else:
        return "write"

# 构建图
workflow = StateGraph(ResearchState)

# 添加节点
workflow.add_node("planner", planner_node)
workflow.add_node("web_searcher", web_search_node)
workflow.add_node("local_retriever", local_rag_node)
workflow.add_node("reflector", reflector_node)
workflow.add_node("writer", writer_node)

# 定义流程
workflow.set_entry_point("planner")
workflow.add_edge("planner", "web_searcher")
workflow.add_edge("web_searcher", "local_retriever")
workflow.add_edge("local_retriever", "reflector")

# 条件分支：reflector → 判断是否补充搜索
workflow.add_conditional_edges(
    "reflector",
    should_continue,
    {
        "search_again": "web_searcher",  # 回到搜索节点
        "write": "writer"
    }
)
workflow.add_edge("writer", END)

# 编译图
graph = workflow.compile()

async def run_research(query: str, event_queue: asyncio.Queue, llm_config: dict = None) -> str:
    """异步运行工作流，并通过队列推送状态事件"""
    if llm_config is None:
        llm_config = {}
    initial_state = {
        "user_query": query,
        "search_queries": [],
        "collected_resources": [],
        "draft_report": "",
        "final_report": "",
        "reflection_feedback": "",
        "need_more_search": False,
        "internal_status": "开始研究...",
        "iteration_count": 0,
        "api_key": llm_config.get("api_key", ""),
        "model": llm_config.get("model", ""),
        "base_url": llm_config.get("base_url", ""),
    }
    # 推送初始状态
    await event_queue.put({"type": "status", "step": "初始化", "message": "开始研究..."})

    # 由于 LangGraph 的异步流式运行，我们可以使用 astream 来逐步执行
    final_state = initial_state.copy()
    async for step in graph.astream(initial_state):
        # step 是一个 dict，key 是节点名，value 是该节点的输出状态
        node_name = list(step.keys())[0]
        node_output = step[node_name]
        # 合并状态
        final_state.update(node_output)
        # 获取状态消息并推送到队列
        status_msg = node_output.get("internal_status", "")
        if status_msg:
            await event_queue.put({"type": "status", "step": node_name, "message": status_msg})
        # 如果 writer 节点完成，推送最终报告
        if node_name == "writer":
            report = node_output.get("final_report", "")
            await event_queue.put({"type": "content", "content": report})
            await event_queue.put({"type": "done"})
        # 可以在这里也推送部分报告（如分段写），此处简化

    return final_state