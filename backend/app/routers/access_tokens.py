from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.access_token import AccessTokenCreate, AccessTokenResponse
from app.services import access_token_service

router = APIRouter()


@router.get("", response_model=list[AccessTokenResponse])
async def list_tokens(db: Session = Depends(get_db)):
    tokens = access_token_service.list_access_tokens(db)
    return [
        AccessTokenResponse(
            id=t.id,
            name=t.name,
            token_prefix=t.token_prefix,
            permissions=t.permissions,
            is_active=t.is_active,
            expires_at=t.expires_at,
            last_used_at=t.last_used_at,
            created_at=t.created_at,
        )
        for t in tokens
    ]


@router.post("", response_model=AccessTokenResponse)
async def create_token(data: AccessTokenCreate, db: Session = Depends(get_db)):
    record, raw_token = access_token_service.create_access_token(db, data)
    return AccessTokenResponse(
        id=record.id,
        name=record.name,
        token=raw_token,  # 仅创建时返回完整 token
        token_prefix=record.token_prefix,
        permissions=record.permissions,
        is_active=record.is_active,
        expires_at=record.expires_at,
        last_used_at=record.last_used_at,
        created_at=record.created_at,
    )


@router.delete("/{token_id}")
async def delete_token(token_id: int, db: Session = Depends(get_db)):
    success = access_token_service.delete_access_token(db, token_id)
    if not success:
        raise HTTPException(status_code=404, detail="Token not found")
    return {"ok": True}


@router.put("/{token_id}/revoke")
async def revoke_token(token_id: int, db: Session = Depends(get_db)):
    success = access_token_service.revoke_access_token(db, token_id)
    if not success:
        raise HTTPException(status_code=404, detail="Token not found")
    return {"ok": True}
