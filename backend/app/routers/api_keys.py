from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.api_key import ApiKeyCreate, ApiKeyUpdate, ApiKeyResponse
from app.services import api_key_service

router = APIRouter()


@router.get("", response_model=list[ApiKeyResponse])
async def list_api_keys(db: Session = Depends(get_db)):
    keys = api_key_service.list_api_keys(db)
    result = []
    for key in keys:
        decrypted = api_key_service.decrypt_key(key.encrypted_key)
        resp = ApiKeyResponse(
            id=key.id,
            name=key.name,
            provider=key.provider,
            api_key=api_key_service.mask_key(decrypted),
            base_url=key.base_url,
            model_name=key.model_name,
            is_active=key.is_active,
            created_at=key.created_at,
        )
        result.append(resp)
    return result


@router.post("", response_model=ApiKeyResponse)
async def create_api_key(data: ApiKeyCreate, db: Session = Depends(get_db)):
    key = api_key_service.create_api_key(db, data)
    decrypted = api_key_service.decrypt_key(key.encrypted_key)
    return ApiKeyResponse(
        id=key.id,
        name=key.name,
        provider=key.provider,
        api_key=api_key_service.mask_key(decrypted),
        base_url=key.base_url,
        model_name=key.model_name,
        is_active=key.is_active,
        created_at=key.created_at,
    )


@router.put("/{key_id}", response_model=ApiKeyResponse)
async def update_api_key(key_id: int, data: ApiKeyUpdate, db: Session = Depends(get_db)):
    key = api_key_service.update_api_key(db, key_id, data)
    if not key:
        raise HTTPException(status_code=404, detail="API Key not found")
    decrypted = api_key_service.decrypt_key(key.encrypted_key)
    return ApiKeyResponse(
        id=key.id,
        name=key.name,
        provider=key.provider,
        api_key=api_key_service.mask_key(decrypted),
        base_url=key.base_url,
        model_name=key.model_name,
        is_active=key.is_active,
        created_at=key.created_at,
    )


@router.delete("/{key_id}")
async def delete_api_key(key_id: int, db: Session = Depends(get_db)):
    success = api_key_service.delete_api_key(db, key_id)
    if not success:
        raise HTTPException(status_code=404, detail="API Key not found")
    return {"ok": True}
