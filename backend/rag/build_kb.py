from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from backend.config import OPENAI_API_KEY, EMBEDDING_MODEL, CHROMA_PERSIST_DIR
from backend.rag.loader import load_documents
import os

def build_knowledge_base(data_dir: str = "../data"):
    if not os.path.exists(data_dir):
        print(f"数据目录 {data_dir} 不存在")
        return

    print("加载文档...")
    documents = load_documents(data_dir)
    if not documents:
        print("未找到任何文档")
        return

    print("分割文本...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", "。", ".", " "]
    )
    chunks = splitter.split_documents(documents)
    print(f"共生成 {len(chunks)} 个文本块")

    print("向量化并存储至 Chroma...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=CHROMA_PERSIST_DIR
)
    vectorstore.persist()
    print(f"知识库构建完成，持久化至 {CHROMA_PERSIST_DIR}")

if __name__ == "__main__":
    build_knowledge_base()