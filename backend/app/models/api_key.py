from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class LLMApiKey(Base):
    __tablename__ = "llm_api_keys"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    provider = Column(String(50), nullable=False)  # openai / anthropic / custom
    encrypted_key = Column(Text, nullable=False)
    base_url = Column(String(500), nullable=True)
    model_name = Column(String(100), nullable=False)
    key_type = Column(String(20), nullable=False, default="chat")  # chat / embedding
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

    agents = relationship("Agent", back_populates="api_key")
