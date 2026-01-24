import os
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings



embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("❌ OPENAI_API_KEY is not set")

BASE_DIR = "chroma_db"

def get_thread_vectorstore(user_id: str,thread_id: str):
    path = os.path.join(
        BASE_DIR,
        f"user_{user_id}",
        f"thread_{thread_id}"
    )

    os.makedirs(path, exist_ok=True)

    collection_name = f"user_{user_id}_thread_{thread_id}"

    return Chroma(
        collection_name=collection_name,
        persist_directory = path,
        embedding_function=embeddings
    )