"""
Retrieval Agent
Queries ChromaDB for similar historical tickets using semantic search
"""

from typing import List, Dict
from backend.rag.chroma_store import ChromaStore


class RetrievalAgent:
    def __init__(self):
        self.store = ChromaStore()

    def run(self, ticket_text: str, category: str = "", k: int = 5) -> List[Dict]:
        """
        Retrieve top-k similar resolved tickets from ChromaDB.
        Optionally filter by category.
        """
        results = self.store.similarity_search(
            query=ticket_text,
            k=k,
            filter_category=category if category else None
        )
        return results
