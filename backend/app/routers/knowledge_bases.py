"""Knowledge base API routes."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.knowledge_base import (
    KnowledgeBaseCreate,
    KnowledgeBaseUpdate,
    KnowledgeBaseResponse,
    DocumentResponse,
)
from app.services import knowledge_base_service

router = APIRouter()


@router.get("", response_model=list[KnowledgeBaseResponse])
async def list_knowledge_bases(db: Session = Depends(get_db)):
    kbs = knowledge_base_service.list_knowledge_bases(db)
    result = []
    for kb in kbs:
        resp = KnowledgeBaseResponse.model_validate(kb)
        resp.document_count = len(kb.documents)
        resp.total_chunks = sum(d.chunk_count for d in kb.documents if d.status == "completed")
        result.append(resp)
    return result


@router.post("", response_model=KnowledgeBaseResponse)
async def create_knowledge_base(data: KnowledgeBaseCreate, db: Session = Depends(get_db)):
    kb = knowledge_base_service.create_knowledge_base(db, data)
    resp = KnowledgeBaseResponse.model_validate(kb)
    resp.document_count = 0
    resp.total_chunks = 0
    return resp


@router.get("/{kb_id}", response_model=KnowledgeBaseResponse)
async def get_knowledge_base(kb_id: int, db: Session = Depends(get_db)):
    kb = knowledge_base_service.get_knowledge_base(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    resp = KnowledgeBaseResponse.model_validate(kb)
    resp.document_count = len(kb.documents)
    resp.total_chunks = sum(d.chunk_count for d in kb.documents if d.status == "completed")
    return resp


@router.put("/{kb_id}", response_model=KnowledgeBaseResponse)
async def update_knowledge_base(kb_id: int, data: KnowledgeBaseUpdate, db: Session = Depends(get_db)):
    kb = knowledge_base_service.update_knowledge_base(db, kb_id, data)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    resp = KnowledgeBaseResponse.model_validate(kb)
    resp.document_count = len(kb.documents)
    resp.total_chunks = sum(d.chunk_count for d in kb.documents if d.status == "completed")
    return resp


@router.delete("/{kb_id}")
async def delete_knowledge_base(kb_id: int, db: Session = Depends(get_db)):
    success = knowledge_base_service.delete_knowledge_base(db, kb_id)
    if not success:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    return {"ok": True}


# ── Document endpoints ──

@router.get("/{kb_id}/documents", response_model=list[DocumentResponse])
async def list_documents(kb_id: int, db: Session = Depends(get_db)):
    kb = knowledge_base_service.get_knowledge_base(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    return kb.documents


@router.post("/{kb_id}/documents", response_model=DocumentResponse)
async def upload_document(kb_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    kb = knowledge_base_service.get_knowledge_base(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    from app.services.document_parser import is_supported_file
    if not is_supported_file(file.filename or ""):
        raise HTTPException(status_code=400, detail="Unsupported file type. Supported: .md, .pdf, .docx")

    doc = knowledge_base_service.upload_document(db, kb_id, file.filename or "unknown", content)
    if not doc:
        raise HTTPException(status_code=500, detail="Failed to process document")

    if doc.status == "failed":
        raise HTTPException(status_code=500, detail=f"Document processing failed: {doc.error_message}")

    return doc


@router.delete("/{kb_id}/documents/{doc_id}")
async def delete_document(kb_id: int, doc_id: int, db: Session = Depends(get_db)):
    success = knowledge_base_service.delete_document(db, doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"ok": True}
