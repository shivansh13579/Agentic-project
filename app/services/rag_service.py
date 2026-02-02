# app/services/rag_service.py
from app.rag.chroma_store import get_thread_vectorstore

class RagService:
    def get_context(self, user_id: str, thread_id: str, query: str) -> str:
        """
        Retrieves relevant document context for a given query.
        Returns empty string if no docs found.
        """
        vectorstore = get_thread_vectorstore(user_id, thread_id)
        
        # Check if store exists and has data
        if not vectorstore or vectorstore._collection.count() == 0:
            return ""

        docs = vectorstore.similarity_search(query, k=4)
        if not docs:
            return ""
            
        return "\n\n".join(doc.page_content for doc in docs)

    def format_prompt(self, query: str, context: str) -> str:
        """Formats the final prompt with or without context."""
        if not context:
            return query
            
        return (
            "You are a helpful assistant. Use the following document context to answer the question.\n\n"
            f"DOCUMENT CONTEXT:\n{context}\n\n"
            f"USER QUESTION:\n{query}"
        )

    
    def query_document(self,user_id: str, thread_id: str,question: str) -> str:
        """
        Pure document Q&A (used when mode == DOCUMENT)
        """
        vectorstore = get_thread_vectorstore(user_id,thread_id)

        if not vectorstore or vectorstore._collection.count() == 0:
            return "❌ No document uploaded for this chat."
        
        docs = vectorstore.similarity_search(question,k=4)

        if not docs: 
            return "I couldn't find anything related in the document."
        
        context = "\n\n".join(d.page_content for d in docs)

        return f"""
Use the following document content to answer clearly.

DOCUMENT:
{context}

QUESTION:
{question}
"""

rag_service = RagService()