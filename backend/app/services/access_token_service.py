from sqlalchemy.orm import Session
from datetime import datetime
from app.models.access_token import AccessToken
from app.schemas.access_token import AccessTokenCreate


def create_access_token(db: Session, data: AccessTokenCreate) -> tuple[AccessToken, str]:
    """创建访问令牌，返回 (db_record, raw_token)"""
    raw_token = AccessToken.generate_token()
    token_hash = AccessToken.hash_token(raw_token)
    token_prefix = raw_token[:8]

    record = AccessToken(
        name=data.name,
        token_hash=token_hash,
        token_prefix=token_prefix,
        permissions=data.permissions,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record, raw_token


def list_access_tokens(db: Session) -> list[AccessToken]:
    return db.query(AccessToken).order_by(AccessToken.created_at.desc()).all()


def verify_token(db: Session, raw_token: str) -> AccessToken | None:
    """验证令牌有效性"""
    token_hash = AccessToken.hash_token(raw_token)
    record = db.query(AccessToken).filter(
        AccessToken.token_hash == token_hash,
        AccessToken.is_active == True,
    ).first()
    if record:
        # 检查过期
        if record.expires_at and record.expires_at < datetime.utcnow():
            return None
        # 更新最后使用时间
        record.last_used_at = datetime.utcnow()
        db.commit()
    return record


def revoke_access_token(db: Session, token_id: int) -> bool:
    record = db.query(AccessToken).filter(AccessToken.id == token_id).first()
    if not record:
        return False
    record.is_active = False
    db.commit()
    return True


def delete_access_token(db: Session, token_id: int) -> bool:
    record = db.query(AccessToken).filter(AccessToken.id == token_id).first()
    if not record:
        return False
    db.delete(record)
    db.commit()
    return True
