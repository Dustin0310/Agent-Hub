from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class KnowledgeBaseCreate(BaseModel):
    name: str
    description: Optional[str] = None
    embedding_model: str = "text-embedding-3-small"
    chunk_strategy: str = "fixed"
    chunk_size: int = 500
    chunk_overlap: int = 50
    retrieval_top_k: int = 5
    retrieval_score_threshold: float = 0.5
    vector_store_type: Optional[str] = None
    vector_store_config: Optional[dict] = None
    api_key_id: Optional[int] = None
    embedding_key_id: Optional[int] = None


class KnowledgeBaseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    embedding_model: Optional[str] = None
    chunk_strategy: Optional[str] = None
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None
    retrieval_top_k: Optional[int] = None
    retrieval_score_threshold: Optional[float] = None
    vector_store_type: Optional[str] = None
    vector_store_config: Optional[dict] = None
    api_key_id: Optional[int] = None
    embedding_key_id: Optional[int] = None
    is_active: Optional[bool] = None


class KnowledgeBaseResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    embedding_model: str
    chunk_strategy: str
    chunk_size: int
    chunk_overlap: int
    retrieval_top_k: int
    retrieval_score_threshold: float
    vector_store_type: Optional[str]
    vector_store_config: Optional[dict]
    api_key_id: Optional[int]
    embedding_key_id: Optional[int]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    document_count: Optional[int] = 0
    total_chunks: Optional[int] = 0

    model_config = {"from_attributes": True}


class DocumentResponse(BaseModel):
    id: int
    knowledge_base_id: int
    filename: str
    file_type: str
    file_size: int
    chunk_count: int
    status: str
    error_message: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
