from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.api_key import LLMApiKey
from app.schemas.api_key import ApiKeyCreate, ApiKeyUpdate, ApiKeyResponse
from app.services import api_key_service

router = APIRouter()


@router.get("", response_model=list[ApiKeyResponse])
async def list_api_keys(key_type: str | None = Query(None, description="Filter by key_type: chat or embedding"), db: Session = Depends(get_db)):
    keys = api_key_service.list_api_keys(db, key_type=key_type)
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
            key_type=key.key_type,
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
        key_type=key.key_type,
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
        key_type=key.key_type,
        is_active=key.is_active,
        created_at=key.created_at,
    )


@router.delete("/{key_id}")
async def delete_api_key(key_id: int, db: Session = Depends(get_db)):
    success, message = api_key_service.delete_api_key(db, key_id)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    return {"ok": True}


@router.post("/{key_id}/test")
async def test_api_key(key_id: int, db: Session = Depends(get_db)):
    """Test connectivity of an API key by making a simple model call."""
    key = db.query(LLMApiKey).filter(LLMApiKey.id == key_id).first()
    if not key:
        raise HTTPException(status_code=404, detail="API Key not found")

    decrypted = api_key_service.decrypt_key(key.encrypted_key)

    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage

        llm = ChatOpenAI(
            api_key=decrypted,
            base_url=key.base_url or None,
            model=key.model_name,
            max_tokens=10,
            timeout=15,
        )
        response = llm.invoke([HumanMessage(content="Hi")])
        return {
            "ok": True,
            "message": f"连接成功！模型: {key.model_name}",
            "response_preview": response.content[:100] if response.content else "",
        }
    except Exception as e:
        error_msg = str(e)
        # Simplify common errors
        if "401" in error_msg or "Unauthorized" in error_msg or "invalid api key" in error_msg.lower():
            return {"ok": False, "message": "API Key 无效或已过期", "detail": error_msg}
        elif "404" in error_msg or "model_not_found" in error_msg:
            return {"ok": False, "message": f"模型 {key.model_name} 不存在", "detail": error_msg}
        elif "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            return {"ok": False, "message": "连接超时，请检查 Base URL 和网络", "detail": error_msg}
        else:
            return {"ok": False, "message": "连接失败", "detail": error_msg}
