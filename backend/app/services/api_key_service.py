from sqlalchemy.orm import Session
from cryptography.fernet import Fernet
from app.models.api_key import LLMApiKey
from app.schemas.api_key import ApiKeyCreate, ApiKeyUpdate
from app.config import get_settings


def _get_fernet() -> Fernet:
    settings = get_settings()
    return Fernet(settings.ENCRYPTION_KEY.encode())


def encrypt_key(api_key: str) -> str:
    return _get_fernet().encrypt(api_key.encode()).decode()


def decrypt_key(encrypted: str) -> str:
    return _get_fernet().decrypt(encrypted.encode()).decode()


def mask_key(api_key: str) -> str:
    if len(api_key) <= 8:
        return "****"
    return api_key[:4] + "****" + api_key[-4:]


def list_api_keys(db: Session, key_type: str | None = None) -> list[LLMApiKey]:
    query = db.query(LLMApiKey)
    if key_type:
        query = query.filter(LLMApiKey.key_type == key_type)
    return query.order_by(LLMApiKey.created_at.desc()).all()


def create_api_key(db: Session, data: ApiKeyCreate) -> LLMApiKey:
    key = LLMApiKey(
        name=data.name,
        provider=data.provider,
        encrypted_key=encrypt_key(data.api_key),
        base_url=data.base_url,
        model_name=data.model_name,
        key_type=data.key_type,
    )
    db.add(key)
    db.commit()
    db.refresh(key)
    return key


def update_api_key(db: Session, key_id: int, data: ApiKeyUpdate) -> LLMApiKey | None:
    key = db.query(LLMApiKey).filter(LLMApiKey.id == key_id).first()
    if not key:
        return None
    if data.name is not None:
        key.name = data.name
    if data.provider is not None:
        key.provider = data.provider
    if data.api_key is not None:
        key.encrypted_key = encrypt_key(data.api_key)
    if data.base_url is not None:
        key.base_url = data.base_url
    if data.model_name is not None:
        key.model_name = data.model_name
    if data.is_active is not None:
        key.is_active = data.is_active
    if data.key_type is not None:
        key.key_type = data.key_type
    db.commit()
    db.refresh(key)
    return key


def delete_api_key(db: Session, key_id: int) -> tuple[bool, str]:
    """Delete an API key. Returns (success, message)."""
    key = db.query(LLMApiKey).filter(LLMApiKey.id == key_id).first()
    if not key:
        return False, "API Key not found"

    # Check if any agents are using this key
    from app.models.agent import Agent
    agents_using = db.query(Agent).filter(Agent.api_key_id == key_id).all()
    if agents_using:
        agent_names = ", ".join(a.name for a in agents_using)
        return False, f"该密钥正在被以下智能体使用: {agent_names}，请先修改或删除相关智能体"

    db.delete(key)
    db.commit()
    return True, "ok"


def get_decrypted_key(db: Session, key_id: int) -> str | None:
    key = db.query(LLMApiKey).filter(LLMApiKey.id == key_id).first()
    if not key:
        return None
    return decrypt_key(key.encrypted_key)
