from langchain_community.tools.tavily_search import TavilySearchResults
from backend.config import TAVILY_API_KEY
from ddgs import DDGS

def get_search_tool():
    if TAVILY_API_KEY:
        return TavilySearchResults(api_key=TAVILY_API_KEY, max_results=3)
    return None

def web_search(query: str) -> str:
    """执行全网搜索并返回文本摘要，内置容错和多后端回退"""
    # 优先用 Tavily
    if TAVILY_API_KEY:
        try:
            tool = TavilySearchResults(api_key=TAVILY_API_KEY, max_results=3)
            results = tool.invoke(query)
            if isinstance(results, list):
                texts = [f"标题：{r.get('title', '')}\n内容：{r.get('content', '')}\n链接：{r.get('url', '')}" for r in results]
                return "\n\n".join(texts)
        except Exception as e:
            pass

    # 回退：直接用 ddgs 库的 API 后端
    try:
        with DDGS() as ddgs:
            raw_results = list(ddgs.text(query, max_results=3, backend="api"))
        if raw_results:
            texts = []
            for r in raw_results[:3]:
                title = r.get("title", "") or r.get("name", "")
                body = r.get("body", "") or r.get("description", "")
                href = r.get("href", "") or r.get("url", "")
                texts.append(f"标题：{title}\n内容：{body}\n链接：{href}")
            return "\n\n".join(texts)
    except Exception as e:
        return f"（搜索服务暂时不可用：{str(e)[:100]}）"

    return "（未找到相关搜索结果）"