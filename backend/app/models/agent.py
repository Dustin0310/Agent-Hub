from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    template_id = Column(Integer, ForeignKey("agent_templates.id"), nullable=False)
    custom_prompt = Column(Text, nullable=True)
    knowledge_base_ids = Column(JSON, nullable=True)
    database_ids = Column(JSON, nullable=True)
    business_knowledge_ids = Column(JSON, nullable=True)
    semantic_model_ids = Column(JSON, nullable=True)
    enabled_skills = Column(JSON, nullable=True)
    enabled_tools = Column(JSON, nullable=True)
    api_key_id = Column(Integer, ForeignKey("llm_api_keys.id"), nullable=True)
    config = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    template = relationship("AgentTemplate", back_populates="agents")
    api_key = relationship("LLMApiKey", back_populates="agents")
    conversations = relationship("Conversation", back_populates="agent", cascade="all, delete-orphan")
