from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MessageSend(BaseModel):
    content: str


class ToolCallResponse(BaseModel):
    id: str
    name: str
    arguments: str
    result: Optional[str] = None


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: Optional[str]
    tool_calls: Optional[list[ToolCallResponse]] = None
    extra_data: Optional[dict] = None
    created_at: datetime

    model_config = {"from_attributes": True}
