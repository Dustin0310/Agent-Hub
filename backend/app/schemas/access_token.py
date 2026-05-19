from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AccessTokenCreate(BaseModel):
    name: str
    permissions: str = "chat"  # comma-separated: chat,agents,conversations


class AccessTokenResponse(BaseModel):
    id: int
    name: str
    token: Optional[str] = None  # 仅在创建时返回完整 token
    token_prefix: str
    permissions: str
    is_active: bool
    expires_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
