from typing import TypedDict, List, Optional, Annotated
import operator

class ResearchState(TypedDict):
    user_query: str                         # 原始课题
    search_queries: List[str]               # 拆解后的搜索关键词
    collected_resources: Annotated[List[str], operator.add]  # 累积的资源片段
    draft_report: str                       # 草稿报告
    final_report: str                       # 最终报告
    reflection_feedback: str                # 反思的反馈意见
    need_more_search: bool                  # 是否需要补充搜索
    internal_status: str                    # 当前执行步骤（用于 SSE 推送）
    iteration_count: int                    # 已执行反思循环次数
    api_key: str                            # 用户自定义 API Key
    model: str                              # 用户选择的模型
    base_url: str                           # 用户指定的 API 地址