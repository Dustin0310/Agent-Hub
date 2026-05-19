from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class AgentTemplate(Base):
    __tablename__ = "agent_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    domain = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)
    execution_pattern = Column(String(30), nullable=False, default="react")  # react / planner_executor / multi_agent
    preset_system_prompt = Column(Text, nullable=True)
    preset_rag_config = Column(JSON, nullable=True)
    available_skills = Column(JSON, nullable=True)
    available_tools = Column(JSON, nullable=True)
    icon = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

    agents = relationship("Agent", back_populates="template")
