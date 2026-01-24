import tempfile
import os
from fastapi import HTTPException
from langchain_community.document_loaders import (
    PyPDFLoader,
    UnstructuredPDFLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.rag.chroma_store import get_thread_vectorstore
import traceback

class DocumentService:
    async def ingest_pdf(self, file_bytes: bytes,user_id: str, thread_id: str, filename: str):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
            f.write(file_bytes)
            temp_path = f.name
        try:
            try:
                loader = PyPDFLoader(temp_path)
                docs = loader.load()
            except Exception:
                loader = UnstructuredPDFLoader(temp_path)
                docs = loader.load()
            if not docs:
                raise HTTPException(
                    status_code=400,
                    detail="No readable text found in PDF",
                )
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
            )
            chunks = splitter.split_documents(docs)
            print("threadId",thread_id)
            vectorstore = get_thread_vectorstore(user_id,thread_id)
            print("threadId",user_id,thread_id)
            vectorstore.add_documents(chunks)
            return {
                "filename": filename,
                "documents": len(docs),
                "chunks": len(chunks),
            }
        except HTTPException:
            raise
        except Exception as e:
            print("❌ DOCUMENT INGEST FAILED")
            print("User ID:", user_id)
            print("Thread ID:", thread_id)
            print("Error Type:", type(e))
            print("Error:", e)
            print("Traceback:")
            traceback.print_exc()
            raise HTTPException(
                status_code=500,
                detail=f"Document processing failed: {str(e)}",
            )
        finally:
            os.remove(temp_path)
    def has_document(self,user_id: str, thread_id: str) -> bool:
        store = get_thread_vectorstore(user_id,thread_id)
        return store._collection.count() > 0

document_service = DocumentService()


