from langchain_openai import ChatOpenAI
from backend.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, LLM_MODEL

def get_llm(state: dict = None, temperature: float = 0.3):
    """返回一个 ChatOpenAI 实例，优先使用 State 中的用户自定义配置"""
    api_key = DEEPSEEK_API_KEY
    base_url = DEEPSEEK_BASE_URL
    model = LLM_MODEL

    if state:
        if state.get("api_key"):
            api_key = state["api_key"]
        if state.get("model"):
            model = state["model"]
        if state.get("base_url"):
            base_url = state["base_url"]

    return ChatOpenAI(
        api_key=api_key,
        base_url=base_url,
        model=model,
        temperature=temperature,
    )