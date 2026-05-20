from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DatabaseConfigCreate(BaseModel):
    name: str
    description: Optional[str] = None
    db_type: str = "mysql"  # mysql / postgresql / sqlite
    host: Optional[str] = None
    port: Optional[int] = None
    database_name: str
    username: Optional[str] = None
    password: Optional[str] = None  # plaintext, will be encrypted on save


class DatabaseConfigUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    db_type: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    database_name: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None  # if provided, re-encrypt
    is_active: Optional[bool] = None


class DatabaseConfigResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    db_type: str
    host: Optional[str]
    port: Optional[int]
    database_name: str
    username: Optional[str]
    # never expose encrypted_password
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DatabaseConfigBrief(BaseModel):
    id: int
    name: str
    db_type: str
    host: Optional[str]
    port: Optional[int]
    database_name: str

    model_config = {"from_attributes": True}


class ConnectionTestResult(BaseModel):
    success: bool
    message: str
    db_type: Optional[str] = None
    database_name: Optional[str] = None
