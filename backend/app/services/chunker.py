"""Document chunking utilities with configurable strategies."""

from app.services.vector_store.base import DocumentChunk


def chunk_text(
    text: str,
    chunk_strategy: str = "fixed",
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    doc_id: str = "",
    metadata: dict | None = None,
) -> list[DocumentChunk]:
    """Split text into chunks based on the specified strategy.

    Args:
        text: The full text to chunk.
        chunk_strategy: 'fixed' or 'sliding_window'.
        chunk_size: Maximum chunk size in characters.
        chunk_overlap: Overlap size in characters (only for sliding_window).
        doc_id: Document identifier for chunk ID generation.
        metadata: Optional metadata to attach to each chunk.

    Returns:
        List of DocumentChunk objects.
    """
    if not text.strip():
        return []

    # Split text into paragraphs first for smarter chunking
    paragraphs = _split_paragraphs(text)

    if chunk_strategy == "sliding_window":
        return _chunk_sliding_window(paragraphs, chunk_size, chunk_overlap, doc_id, metadata)
    else:
        return _chunk_fixed(paragraphs, chunk_size, doc_id, metadata)


def _split_paragraphs(text: str) -> list[str]:
    """Split text into paragraphs, filtering empty ones."""
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def _chunk_fixed(
    paragraphs: list[str],
    chunk_size: int,
    doc_id: str,
    metadata: dict | None = None,
) -> list[DocumentChunk]:
    """Fixed-size chunking: no overlap between chunks."""
    chunks = []
    current_content = ""

    for para in paragraphs:
        if len(current_content) + len(para) + 2 > chunk_size and current_content:
            chunks.append(current_content.strip())
            current_content = para
        else:
            current_content = current_content + "\n\n" + para if current_content else para

    if current_content.strip():
        chunks.append(current_content.strip())

    return [
        DocumentChunk(
            id=f"{doc_id}_chunk_{i}",
            content=chunk,
            metadata={**(metadata or {}), "chunk_index": i, "doc_id": doc_id},
        )
        for i, chunk in enumerate(chunks)
    ]


def _chunk_sliding_window(
    paragraphs: list[str],
    chunk_size: int,
    chunk_overlap: int,
    doc_id: str,
    metadata: dict | None = None,
) -> list[DocumentChunk]:
    """Sliding window chunking with overlap between adjacent chunks."""
    # First, create a flat text from paragraphs
    full_text = "\n\n".join(paragraphs)

    chunks = []
    start = 0
    chunk_index = 0

    while start < len(full_text):
        end = start + chunk_size
        chunk_content = full_text[start:end].strip()

        if chunk_content:
            chunks.append(chunk_content)
            chunk_index += 1

        # Move forward by (chunk_size - overlap)
        step = max(chunk_size - chunk_overlap, 1)
        start += step

        # If the remaining text is shorter than overlap, stop
        if start >= len(full_text):
            break

    return [
        DocumentChunk(
            id=f"{doc_id}_chunk_{i}",
            content=chunk,
            metadata={**(metadata or {}), "chunk_index": i, "doc_id": doc_id},
        )
        for i, chunk in enumerate(chunks)
    ]
