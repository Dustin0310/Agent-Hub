"""Vector store factory and module exports."""

from app.services.vector_store.base import BaseVectorStore, DocumentChunk, SearchResult
from app.config import get_settings


def get_vector_store(
    store_type: str | None = None,
    store_config: dict | None = None,
) -> BaseVectorStore:
    """Factory function to create a vector store instance.

    Args:
        store_type: Override the global VECTOR_STORE_TYPE. Falls back to config.
        store_config: Override config for the specific store backend.

    Returns:
        A BaseVectorStore implementation instance.
    """
    settings = get_settings()
    vs_type = (store_type or settings.VECTOR_STORE_TYPE or "chroma").lower()

    if vs_type == "chroma":
        from app.services.vector_store.chroma_store import ChromaVectorStore
        return ChromaVectorStore()
    elif vs_type == "pgvector":
        from app.services.vector_store.pgvector_store import PgVectorStore
        config = store_config or {}
        return PgVectorStore(
            connection_string=config.get(
                "connection_string",
                getattr(settings, "PGVECTOR_CONNECTION_STRING", ""),
            ),
            table_prefix=config.get("table_prefix", "kb_vectors_"),
        )
    elif vs_type == "milvus":
        from app.services.vector_store.milvus_store import MilvusVectorStore
        config = store_config or {}
        return MilvusVectorStore(
            host=config.get("host", getattr(settings, "MILVUS_HOST", "localhost")),
            port=config.get("port", getattr(settings, "MILVUS_PORT", 19530)),
            collection_prefix=config.get("collection_prefix", "kb_"),
        )
    else:
        raise ValueError(f"Unknown vector store type: {vs_type}")


__all__ = ["BaseVectorStore", "DocumentChunk", "SearchResult", "get_vector_store"]
