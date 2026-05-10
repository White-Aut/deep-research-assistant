from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
import os

def load_documents(data_dir: str):
    docs = []
    pdf_dir = os.path.join(data_dir, "pdfs")
    md_dir = os.path.join(data_dir, "markdown")
    txt_dir = os.path.join(data_dir, "txt")

    for filename in os.listdir(pdf_dir):
        if filename.endswith(".pdf"):
            loader = PyPDFLoader(os.path.join(pdf_dir, filename))
            docs.extend(loader.load())
    for filename in os.listdir(md_dir):
        if filename.endswith(".md"):
            loader = UnstructuredMarkdownLoader(os.path.join(md_dir, filename))
            docs.extend(loader.load())
    for filename in os.listdir(txt_dir):
        if filename.endswith(".txt"):
            loader = TextLoader(os.path.join(txt_dir, filename), encoding="utf-8")
            docs.extend(loader.load())
    return docs