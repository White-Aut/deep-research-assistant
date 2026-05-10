import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"   # 指向根目录的 .env
load_dotenv(dotenv_path=env_path)

# ---------- DeepSeek 配置 ----------
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "D_YOUR_API_KEY_HERE")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-v4-flash")

# ---------- OpenAI Embedding 配置（仅用于 RAG） ----------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "G_YOUR_API_KEY_HERE")
EMBEDDING_MODEL = "text-embedding-ada-002"

CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(__file__), "rag", "chroma_db")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", None)
MAX_REFLECTION_ITERATIONS = 2