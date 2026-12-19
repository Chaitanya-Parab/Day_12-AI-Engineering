"""Persistent ChromaDB operations for the semantic search application."""

from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict
from uuid import uuid4

import chromadb

from embedding import embed_text


VECTOR_DB_DIR = Path(__file__).resolve().parent / "vector_db"
COLLECTION_NAME = "mini_semantic_search"


class Document(TypedDict):
    """A stored document ready to display in the Streamlit interface."""

    id: str
    title: str
    content: str
    category: str


class SearchResult(Document):
    """A stored document with its semantic similarity score."""

    similarity: float


class VectorStore:
    """Small wrapper around a persistent Chroma collection."""

    def __init__(self) -> None:
        # Chroma creates its database files in this folder and reuses them on restart.
        VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def count_documents(self) -> int:
        """Return the number of documents currently stored."""
        return self.collection.count()

    def add_document(self, title: str, content: str, category: str) -> str:
        """Embed and store one document, returning its unique identifier."""
        if not title.strip() or not content.strip() or not category.strip():
            raise ValueError("Title, content, and category must not be empty.")

        document_id = str(uuid4())
        embedding = embed_text(content)
        self.collection.add(
            ids=[document_id],
            documents=[content],
            embeddings=[embedding],
            metadatas=[
                {
                    "title": title.strip(),
                    "category": category.strip(),
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            ],
        )
        return document_id

    def list_documents(self) -> list[Document]:
        """Return every stored document, newest first."""
        stored = self.collection.get(include=["documents", "metadatas"])
        documents: list[Document] = []
        for index, document_id in enumerate(stored["ids"]):
            metadata = (stored["metadatas"] or [])[index] or {}
            content = (stored["documents"] or [])[index] or ""
            documents.append(
                {
                    "id": document_id,
                    "title": str(metadata.get("title", "Untitled")),
                    "content": content,
                    "category": str(metadata.get("category", "General")),
                }
            )

        created_at = {
            document_id: (metadata or {}).get("created_at", "")
            for document_id, metadata in zip(
                stored["ids"], stored["metadatas"] or [], strict=True
            )
        }
        return sorted(
            documents,
            key=lambda document: created_at[document["id"]],
            reverse=True,
        )

    def list_categories(self) -> list[str]:
        """Return the distinct categories already used by stored documents."""
        stored = self.collection.get(include=["metadatas"])
        categories = {
            str(metadata["category"])
            for metadata in stored["metadatas"] or []
            if metadata and metadata.get("category")
        }
        return sorted(categories)

    def search(
        self, query: str, category: str | None = None, limit: int = 5
    ) -> list[SearchResult]:
        """Find the closest documents, optionally limited to one category."""
        if not query.strip():
            raise ValueError("Search query must not be empty.")
        if limit < 1:
            raise ValueError("Search result limit must be at least one.")

        if self.count_documents() == 0:
            return []

        query_options: dict[str, object] = {
            "query_embeddings": [embed_text(query)],
            "n_results": limit,
            "include": ["documents", "metadatas", "distances"],
        }
        if category is not None:
            query_options["where"] = {"category": category}

        matches = self.collection.query(**query_options)
        ids = matches["ids"][0]
        documents = matches["documents"][0] or []
        metadatas = matches["metadatas"][0] or []
        distances = matches["distances"][0] or []

        results: list[SearchResult] = []
        for document_id, content, metadata, distance in zip(
            ids, documents, metadatas, distances, strict=True
        ):
            details = metadata or {}
            results.append(
                {
                    "id": document_id,
                    "title": str(details.get("title", "Untitled")),
                    "content": content or "",
                    "category": str(details.get("category", "General")),
                    "similarity": max(0.0, min(1.0, 1.0 - float(distance))),
                }
            )
        return results

    def delete_document(self, document_id: str) -> None:
        """Delete a document by its identifier."""
        if not document_id.strip():
            raise ValueError("Document identifier must not be empty.")
        self.collection.delete(ids=[document_id])
