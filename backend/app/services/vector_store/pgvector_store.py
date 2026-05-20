"""PostgreSQL + pgvector vector store implementation (stub)."""

from app.services.vector_store.base import BaseVectorStore, DocumentChunk, SearchResult


class PgVectorStore(BaseVectorStore):
    """PostgreSQL pgvector-based vector store.

    Requires: psycopg2, pgvector extension enabled in PostgreSQL.
    Configuration via vector_store_config:
        {
            "connection_string": "postgresql://user:pass@localhost:5432/agent_hub",
            "table_prefix": "kb_vectors_"
        }
    """

    def __init__(self, connection_string: str = "", table_prefix: str = "kb_vectors_"):
        self._connection_string = connection_string
        self._table_prefix = table_prefix
        # TODO: Initialize psycopg2 connection pool when pgvector is configured
        raise NotImplementedError(
            "pgvector store is not yet implemented. "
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
