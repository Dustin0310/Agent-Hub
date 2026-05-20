"""Abstract base class for vector store backends."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DocumentChunk:
    """A single chunk of a document to be stored in the vector store."""
    id: str
    content: str
    metadata: dict = field(default_factory=dict)
    embedding: Optional[list[float]] = None


@dataclass
class SearchResult:
    """A single search result from the vector store."""
    id: str
    content: str
    score: float
    metadata: dict = field(default_factory=dict)


class BaseVectorStore(ABC):
    """Abstract base class for vector store implementations."""

    @abstractmethod
    def upsert(self, collection: str, documents: list[DocumentChunk]) -> None:
        """Insert or update documents in a collection."""
        ...

    @abstractmethod
    def query(
        self,
        collection: str,
        query_embedding: list[float],
        top_k: int = 5,
        score_threshold: float = 0.5,
    ) -> list[SearchResult]:
        """Query the collection for similar documents."""
        ...

    @abstractmethod
    def delete_collection(self, collection: str) -> None:
        """Delete an entire collection."""
        ...

    @abstractmethod
    def count(self, collection: str) -> int:
        """Count documents in a collection."""
        ...
