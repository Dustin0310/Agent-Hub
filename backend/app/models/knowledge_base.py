from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class KnowledgeBase(Base):
    __tablename__ = "knowledge_bases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    embedding_model = Column(String(100), nullable=False, default="text-embedding-3-small")
    chunk_strategy = Column(String(30), nullable=False, default="fixed")
    chunk_size = Column(Integer, nullable=False, default=500)
    chunk_overlap = Column(Integer, nullable=False, default=50)
    retrieval_top_k = Column(Integer, nullable=False, default=5)
    retrieval_score_threshold = Column(Float, nullable=False, default=0.5)
    vector_store_type = Column(String(20), nullable=True)
    vector_store_config = Column(JSON, nullable=True)
    api_key_id = Column(Integer, ForeignKey("llm_api_keys.id"), nullable=True)
    embedding_key_id = Column(Integer, ForeignKey("llm_api_keys.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    api_key = relationship("LLMApiKey", foreign_keys=[api_key_id])
    embedding_key = relationship("LLMApiKey", foreign_keys=[embedding_key_id])
    documents = relationship("Document", back_populates="knowledge_base", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    knowledge_base_id = Column(Integer, ForeignKey("knowledge_bases.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False, default=0)
    chunk_count = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="pending")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    knowledge_base = relationship("KnowledgeBase", back_populates="documents")
