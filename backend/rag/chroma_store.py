"""
ChromaDB Vector Store
Handles embedding generation and semantic similarity search
for IT ticket RAG pipeline
"""

import os
import uuid
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer


class ChromaStore:
    COLLECTION_NAME = "it_tickets"

    def __init__(self):
        self.persist_dir = os.getenv("CHROMA_PERSIST_DIR", "chroma_db")
        self.model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        
        # Create directory if it doesn't exist
        os.makedirs(self.persist_dir, exist_ok=True)
        
        self.embedding_model = SentenceTransformer(self.model_name)
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

    def _embed(self, texts: List[str]) -> List[List[float]]:
        embeddings = self.embedding_model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def add_resolved_ticket(
        self,
        ticket_id: str,
        description: str,
        category: str,
        priority: str,
        resolution: str
    ):
        """Add a resolved ticket to ChromaDB."""
        embedding = self._embed([description])[0]
        self.collection.add(
            ids=[ticket_id],
            embeddings=[embedding],
            documents=[description],
            metadatas=[{
                "category": category,
                "priority": priority,
                "resolution": resolution,
                "ticket_id": ticket_id
            }]
        )

    def bulk_ingest(self, tickets: List[Dict]):
        """Bulk ingest resolved tickets into ChromaDB."""
        ids, embeddings, documents, metadatas = [], [], [], []

        for ticket in tickets:
            ticket_id = ticket.get("id", str(uuid.uuid4()))
            description = ticket.get("description", "")
            if not description:
                continue

            ids.append(ticket_id)
            documents.append(description)
            metadatas.append({
                "category": ticket.get("category", "Unknown"),
                "priority": ticket.get("priority", "Medium"),
                "resolution": ticket.get("resolution", "No resolution recorded"),
                "ticket_id": ticket_id
            })

        if ids:
            embeddings = self._embed(documents)
            # Batch in chunks of 100
            batch_size = 100
            for i in range(0, len(ids), batch_size):
                self.collection.add(
                    ids=ids[i:i+batch_size],
                    embeddings=embeddings[i:i+batch_size],
                    documents=documents[i:i+batch_size],
                    metadatas=metadatas[i:i+batch_size]
                )

        print(f"Ingested {len(ids)} tickets into ChromaDB")

    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_category: Optional[str] = None
    ) -> List[Dict]:
        """Search for similar tickets by semantic similarity."""
        query_embedding = self._embed([query])[0]

        where = {"category": filter_category} if filter_category else None

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(k, max(self.collection.count(), 1)),
            where=where,
            include=["documents", "metadatas", "distances"]
        )

        similar = []
        if results["ids"] and results["ids"][0]:
            for idx, doc_id in enumerate(results["ids"][0]):
                meta = results["metadatas"][0][idx]
                distance = results["distances"][0][idx]
                similarity = round(1 - distance, 3)
                similar.append({
                    "ticket_id": doc_id,
                    "description": results["documents"][0][idx],
                    "category": meta.get("category"),
                    "priority": meta.get("priority"),
                    "resolution": meta.get("resolution"),
                    "similarity_score": similarity
                })

        return similar

    def get_collection_count(self) -> int:
        return self.collection.count()

    def delete_ticket(self, ticket_id: str):
        self.collection.delete(ids=[ticket_id])
