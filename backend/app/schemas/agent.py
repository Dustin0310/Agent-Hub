from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AgentCreate(BaseModel):
    name: str
    template_id: int
    custom_prompt: Optional[str] = None
    enabled_skills: Optional[list[str]] = None
    enabled_tools: Optional[list[str]] = None
    api_key_id: Optional[int] = None
    knowledge_base_ids: Optional[list[int]] = None
    database_ids: Optional[list[int]] = None
    business_knowledge_ids: Optional[list[int]] = None
    semantic_model_ids: Optional[list[int]] = None
    config: Optional[dict] = None


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    custom_prompt: Optional[str] = None
    enabled_skills: Optional[list[str]] = None
    enabled_tools: Optional[list[str]] = None
    api_key_id: Optional[int] = None
    knowledge_base_ids: Optional[list[int]] = None
    database_ids: Optional[list[int]] = None
    business_knowledge_ids: Optional[list[int]] = None
    semantic_model_ids: Optional[list[int]] = None
    config: Optional[dict] = None
    is_active: Optional[bool] = None


class AgentResponse(BaseModel):
    id: int
    name: str
    template_id: int
    template: Optional["TemplateBrief"] = None
    custom_prompt: Optional[str]
    enabled_skills: Optional[list[str]]
    enabled_tools: Optional[list[str]]
    api_key_id: Optional[int]
    api_key: Optional["ApiKeyBrief"] = None
    knowledge_base_ids: Optional[list[int]]
    database_ids: Optional[list[int]]
    business_knowledge_ids: Optional[list[int]]
    semantic_model_ids: Optional[list[int]]
    config: Optional[dict]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


from app.schemas.agent_template import TemplateBrief
from app.schemas.api_key import ApiKeyBrief

AgentResponse.model_rebuild()
