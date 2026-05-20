"""ChromaDB vector store implementation."""

import chromadb
from app.services.vector_store.base import BaseVectorStore, DocumentChunk, SearchResult
from app.config import get_settings


class ChromaVectorStore(BaseVectorStore):
    """ChromaDB-based vector store with local file persistence."""

    def __init__(self):
        settings = get_settings()
        persist_dir = settings.CHROMA_PERSIST_DIR or "./chroma_data"
        self._client = chromadb.PersistentClient(path=persist_dir)

    def _get_or_create_collection(self, collection: str):
        return self._client.get_or_create_collection(
            name=collection,
            metadata={"hnsw:space": "cosine"},
        )

    def upsert(self, collection: str, documents: list[DocumentChunk]) -> None:
        col = self._get_or_create_collection(collection)
        ids = [d.id for d in documents]
        contents = [d.content for d in documents]
        metadatas = [d.metadata for d in documents]
        embeddings = [d.embedding for d in documents if d.embedding is not None]

        if embeddings and len(embeddings) == len(documents):
            col.upsert(ids=ids, documents=contents, metadatas=metadatas, embeddings=embeddings)
        else:
            # Let ChromaDB use its default embedding function
            col.upsert(ids=ids, documents=contents, metadatas=metadatas)

    def query(
        self,
        collection: str,
        query_embedding: list[float],
        top_k: int = 5,
        score_threshold: float = 0.5,
    ) -> list[SearchResult]:
        try:
            col = self._client.get_collection(collection)
        except Exception:
            return []

        results = col.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "distances", "metadatas"],
        )

        search_results = []
        if results and results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                distance = results["distances"][0][i] if results["distances"] else 1.0
                # ChromaDB cosine distance: 0 = identical, 2 = opposite
                # Convert to similarity score: 1 - distance/2
                score = 1.0 - distance / 2.0
                if score >= score_threshold:
                    search_results.append(SearchResult(
                        id=doc_id,
                        content=results["documents"][0][i] if results["documents"] else "",
                        score=score,
                        metadata=results["metadatas"][0][i] if results["metadatas"] else {},
                    ))
        return search_results

    def delete_collection(self, collection: str) -> None:
        try:
            self._client.delete_collection(collection)
        except Exception:
            pass

    def count(self, collection: str) -> int:
        try:
            col = self._client.get_collection(collection)
            return col.count()
        except Exception:
            return 0
