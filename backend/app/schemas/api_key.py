from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ApiKeyCreate(BaseModel):
    name: str
    provider: str  # openai / anthropic / custom
    api_key: str
    base_url: Optional[str] = None
    model_name: str
    key_type: str = "chat"  # chat / embedding


class ApiKeyUpdate(BaseModel):
    name: Optional[str] = None
    provider: Optional[str] = None
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model_name: Optional[str] = None
    key_type: Optional[str] = None
    is_active: Optional[bool] = None


class ApiKeyResponse(BaseModel):
    id: int
    name: str
    provider: str
    api_key: str  # masked
    base_url: Optional[str]
    model_name: str
    key_type: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ApiKeyBrief(BaseModel):
    id: int
    name: str
    provider: str
    key_type: str

    model_config = {"from_attributes": True}
