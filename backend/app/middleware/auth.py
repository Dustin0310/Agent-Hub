from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.access_token import AccessToken
from app.services import access_token_service


async def get_current_token(
    authorization: str = Header(default="", alias="Authorization"),
    db: Session = Depends(get_db),
) -> AccessToken:
    """从 Authorization header 验证访问令牌"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")

    # 支持 Bearer ah_xxx 格式或直接 ah_xxx
    token_str = authorization
    if token_str.startswith("Bearer "):
        token_str = token_str[7:].strip()

    if not token_str.startswith("ah_"):
        raise HTTPException(status_code=401, detail="Invalid token format")

    record = access_token_service.verify_token(db, token_str)
    if not record:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return record
