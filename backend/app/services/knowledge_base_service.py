"""Knowledge base service: CRUD, document processing, RAG retrieval."""

import os
import uuid
from sqlalchemy.orm import Session
from app.models.knowledge_base import KnowledgeBase, Document
from app.schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate
from app.services.vector_store import get_vector_store, DocumentChunk, SearchResult
from app.services.document_parser import parse_document, get_file_type, is_supported_file
from app.services.chunker import chunk_text
from app.services.api_key_service import decrypt_key
from app.models.api_key import LLMApiKey
from app.config import get_settings


# ── Knowledge Base CRUD ──

def list_knowledge_bases(db: Session) -> list[KnowledgeBase]:
    return db.query(KnowledgeBase).order_by(KnowledgeBase.created_at.desc()).all()


def get_knowledge_base(db: Session, kb_id: int) -> KnowledgeBase | None:
    return db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()


def create_knowledge_base(db: Session, data: KnowledgeBaseCreate) -> KnowledgeBase:
    kb = KnowledgeBase(**data.model_dump())
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb


def update_knowledge_base(db: Session, kb_id: int, data: KnowledgeBaseUpdate) -> KnowledgeBase | None:
    kb = get_knowledge_base(db, kb_id)
    if not kb:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(kb, key, value)
    db.commit()
    db.refresh(kb)
    return kb


def delete_knowledge_base(db: Session, kb_id: int) -> bool:
    kb = get_knowledge_base(db, kb_id)
    if not kb:
        return False

    # Delete vector store collection
    try:
        vs = get_vector_store(kb.vector_store_type, kb.vector_store_config)
        vs.delete_collection(f"kb_{kb_id}")
    except Exception:
        pass

    # Delete uploaded files
    for doc in kb.documents:
        _delete_file(doc.file_path)

    db.delete(kb)
    db.commit()
    return True


# ── Document Upload & Processing ──

def upload_document(db: Session, kb_id: int, filename: str, file_content: bytes) -> Document | None:
    """Upload a document to a knowledge base and process it."""
    kb = get_knowledge_base(db, kb_id)
    if not kb:
        return None

    if not is_supported_file(filename):
        return None

    file_type = get_file_type(filename)

    # Save file to disk
    settings = get_settings()
    upload_dir = settings.UPLOAD_DIR or "./uploads"
    kb_dir = os.path.join(upload_dir, f"kb_{kb_id}")
    os.makedirs(kb_dir, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex[:8]}_{filename}"
    file_path = os.path.join(kb_dir, unique_name)

    with open(file_path, "wb") as f:
        f.write(file_content)

    # Create document record
    doc = Document(
        knowledge_base_id=kb_id,
        filename=filename,
        file_type=file_type,
        file_path=file_path,
        file_size=len(file_content),
        status="pending",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Process the document
    try:
        _process_document(db, kb, doc)
    except Exception as e:
        doc.status = "failed"
        doc.error_message = str(e)
        db.commit()

    db.refresh(doc)
    return doc


def _process_document(db: Session, kb: KnowledgeBase, doc: Document) -> None:
    """Parse, chunk, embed, and store a document."""
    doc.status = "processing"
    db.commit()

    # 1. Parse document
    text = parse_document(doc.file_path, doc.file_type)

    # 2. Chunk
    chunks = chunk_text(
        text=text,
        chunk_strategy=kb.chunk_strategy,
        chunk_size=kb.chunk_size,
        chunk_overlap=kb.chunk_overlap,
        doc_id=f"doc_{doc.id}",
        metadata={
            "document_id": doc.id,
            "filename": doc.filename,
            "knowledge_base_id": kb.id,
        },
    )

    # 3. Get embeddings
    _embed_chunks(chunks, kb, db)

    # 4. Store in vector store
    vs = get_vector_store(kb.vector_store_type, kb.vector_store_config)
    collection = f"kb_{kb.id}"
    vs.upsert(collection, chunks)

    # 5. Update document status
    doc.chunk_count = len(chunks)
    doc.status = "completed"
    db.commit()


def _get_embedding_key(kb: KnowledgeBase, db: Session) -> tuple[LLMApiKey, str] | None:
    """Get the embedding API key record and model name for a knowledge base.

    Priority: embedding_key_id → api_key_id + embedding_model.
    Returns (api_key_record, model_name) or None.
    """
    # Priority 1: embedding_key_id (new field)
    if kb.embedding_key_id:
        api_key_record = db.query(LLMApiKey).filter(LLMApiKey.id == kb.embedding_key_id).first()
        if api_key_record:
            return api_key_record, api_key_record.model_name

    # Priority 2: api_key_id + embedding_model (legacy)
    if kb.api_key_id:
        api_key_record = db.query(LLMApiKey).filter(LLMApiKey.id == kb.api_key_id).first()
        if api_key_record:
            return api_key_record, kb.embedding_model

    return None


def _embed_chunks(chunks: list[DocumentChunk], kb: KnowledgeBase, db: Session) -> None:
    """Generate embeddings for chunks using the configured embedding model."""
    result = _get_embedding_key(kb, db)
    if not result:
        return  # Let vector store use its default embedding

    api_key_record, model_name = result
    decrypted_key = decrypt_key(api_key_record.encrypted_key)

    # Use LangChain OpenAI embeddings
    try:
        from langchain_openai import OpenAIEmbeddings

        embedding_model = OpenAIEmbeddings(
            model=model_name,
            api_key=decrypted_key,
            base_url=api_key_record.base_url or None,
        )

        texts = [c.content for c in chunks]
        embeddings = embedding_model.embed_documents(texts)

        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = embedding
    except Exception as e:
        # If embedding fails, let the vector store handle it with its default
        print(f"[KB] Embedding failed, using vector store default: {e}")


def delete_document(db: Session, doc_id: int) -> bool:
    """Delete a document and its chunks from the vector store."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        return False

    kb = doc.knowledge_base

    # Remove chunks from vector store
    try:
        vs = get_vector_store(kb.vector_store_type, kb.vector_store_config)
        collection = f"kb_{kb.id}"
        # Delete by metadata filter
        vs._get_or_create_collection = None  # ChromaDB doesn't support easy partial delete
        # Re-approach: rebuild collection without this doc's chunks
        _rebuild_collection_without_doc(db, kb, doc)
    except Exception:
        pass

    # Delete file from disk
    _delete_file(doc.file_path)

    db.delete(doc)
    db.commit()
    return True


def _rebuild_collection_without_doc(db: Session, kb: KnowledgeBase, exclude_doc: Document) -> None:
    """Rebuild the vector store collection without the specified document."""
    vs = get_vector_store(kb.vector_store_type, kb.vector_store_config)
    collection = f"kb_{kb.id}"

    # Collect all remaining completed documents
    remaining_chunks = []
    for doc in kb.documents:
        if doc.id == exclude_doc.id or doc.status != "completed":
            continue
        try:
            text = parse_document(doc.file_path, doc.file_type)
            chunks = chunk_text(
                text=text,
                chunk_strategy=kb.chunk_strategy,
                chunk_size=kb.chunk_size,
                chunk_overlap=kb.chunk_overlap,
                doc_id=f"doc_{doc.id}",
                metadata={
                    "document_id": doc.id,
                    "filename": doc.filename,
                    "knowledge_base_id": kb.id,
                },
            )
            _embed_chunks(chunks, kb, db)
            remaining_chunks.extend(chunks)
        except Exception:
            continue

    # Delete and recreate collection
    vs.delete_collection(collection)
    if remaining_chunks:
        vs.upsert(collection, remaining_chunks)


def _delete_file(file_path: str) -> None:
    """Delete a file from disk if it exists."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass


# ── RAG Retrieval ──

def retrieve_context(db: Session, knowledge_base_ids: list[int], query: str, top_k: int | None = None) -> list[SearchResult]:
    """Retrieve relevant context from knowledge bases for a given query.

    Args:
        db: Database session.
        knowledge_base_ids: List of knowledge base IDs to search.
        query: The user's query text.
        top_k: Override top_k per knowledge base.

    Returns:
        Combined search results from all knowledge bases.
    """
    all_results: list[SearchResult] = []

    for kb_id in knowledge_base_ids:
        kb = get_knowledge_base(db, kb_id)
        if not kb or not kb.is_active:
            continue

        # Get query embedding
        query_embedding = _get_query_embedding(kb, query, db)
        if not query_embedding:
            continue

        # Query vector store
        try:
            vs = get_vector_store(kb.vector_store_type, kb.vector_store_config)
            collection = f"kb_{kb.id}"
            k = top_k or kb.retrieval_top_k
            results = vs.query(
                collection=collection,
                query_embedding=query_embedding,
                top_k=k,
                score_threshold=kb.retrieval_score_threshold,
            )
            all_results.extend(results)
        except Exception as e:
            print(f"[RAG] Query failed for KB {kb_id}: {e}")
            continue

    # Sort by score descending
    all_results.sort(key=lambda r: r.score, reverse=True)
    return all_results


def _get_query_embedding(kb: KnowledgeBase, query: str, db: Session) -> list[float] | None:
    """Get embedding for a query string."""
    result = _get_embedding_key(kb, db)
    if not result:
        return None

    api_key_record, model_name = result
    decrypted_key = decrypt_key(api_key_record.encrypted_key)

    try:
        from langchain_openai import OpenAIEmbeddings

        embedding_model = OpenAIEmbeddings(
            model=model_name,
            api_key=decrypted_key,
            base_url=api_key_record.base_url or None,
        )
        return embedding_model.embed_query(query)
    except Exception as e:
        print(f"[RAG] Query embedding failed: {e}")
        return None
