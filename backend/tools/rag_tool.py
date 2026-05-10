from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from backend.config import OPENAI_API_KEY, EMBEDDING_MODEL, CHROMA_PERSIST_DIR
import os
from langchain_community.embeddings import HuggingFaceEmbeddings

def get_vectorstore():
    if not os.path.isdir(CHROMA_PERSIST_DIR):
        return None
    try:
        contents = os.listdir(CHROMA_PERSIST_DIR)
        if len(contents) == 0:
            return None
    except Exception:
        return None
    try:
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        return Chroma(persist_directory=CHROMA_PERSIST_DIR, embedding_function=embeddings)
    except Exception:
        return None

def local_rag_search(query: str, k: int = 3) -> str:
    """从本地向量数据库中检索相关内容"""
    vectorstore = get_vectorstore()
    if vectorstore is None:
        return "（本地知识库为空）"
    try:
        docs = vectorstore.similarity_search(query, k=k)
        results = "\n\n".join([f"【本地资料片段】\n{d.page_content}" for d in docs])
        return results
    except Exception as e:
        return f"（本地知识库检索失败：{e}）"