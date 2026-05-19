import secrets
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class AccessToken(Base):
    """API 访问令牌 — 用于外部调用本系统 API"""
    __tablename__ = "access_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    token_hash = Column(String(128), nullable=False, unique=True)  # SHA-256 hash
    token_prefix = Column(String(12), nullable=False)  # 前缀用于展示 ah_xxxx****
    permissions = Column(String(200), nullable=True, default="chat")  # 逗号分隔: chat,agents,conversations
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime, nullable=True)
    last_used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    @staticmethod
    def generate_token() -> str:
        """生成 ah_ 前缀的访问令牌"""
        raw = secrets.token_urlsafe(32)
        return f"ah_{raw}"

    @staticmethod
    def hash_token(token: str) -> str:
        import hashlib
        return hashlib.sha256(token.encode()).hexdigest()
