from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SkillItem(BaseModel):
    id: str
    name: str
    description: str


class ToolItem(BaseModel):
    id: str
    name: str
    description: str


class AgentTemplateResponse(BaseModel):
    id: int
    name: str
    domain: str
    description: Optional[str]
    execution_pattern: str
    preset_system_prompt: Optional[str]
    preset_rag_config: Optional[dict]
    available_skills: Optional[list[SkillItem]]
    available_tools: Optional[list[ToolItem]]
    icon: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TemplateBrief(BaseModel):
    id: int
    name: str
    domain: str

    model_config = {"from_attributes": True}
