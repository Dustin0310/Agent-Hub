"""Milvus vector store implementation (stub)."""

from app.services.vector_store.base import BaseVectorStore, DocumentChunk, SearchResult


class MilvusVectorStore(BaseVectorStore):
    """Milvus-based distributed vector store.

    Requires: pymilvus package.
    Configuration via vector_store_config:
        {
            "host": "localhost",
            "port": 19530,
            "collection_prefix": "kb_"
        }
    """

    def __init__(self, host: str = "localhost", port: int = 19530, collection_prefix: str = "kb_"):
        self._host = host
        self._port = port
        self._collection_prefix = collection_prefix
        # TODO: Initialize pymilvus connection when Milvus is configured
        raise NotImplementedError(
            "Milvus store is not yet implemented. "
            "Please use 'chroma' as VECTOR_STORE_TYPE for now."
        )

    def upsert(self, collection: str, documents: list[DocumentChunk]) -> None:
        raise NotImplementedError

    def query(
        self,
        collection: str,
        query_embedding: list[float],
        top_k: int = 5,
        score_threshold: float = 0.5,
    ) -> list[SearchResult]:
        raise NotImplementedError

    def delete_collection(self, collection: str) -> None:
        raise NotImplementedError

    def count(self, collection: str) -> int:
        raise NotImplementedError
