from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.conversation import ConversationCreate, ConversationResponse
from app.services import conversation_service

router = APIRouter()


@router.get("/agents/{agent_id}/conversations", response_model=list[ConversationResponse])
async def list_conversations(agent_id: int, db: Session = Depends(get_db)):
    return conversation_service.list_conversations(db, agent_id)


@router.post("/agents/{agent_id}/conversations", response_model=ConversationResponse)
async def create_conversation(
    agent_id: int,
    data: ConversationCreate | None = None,
    db: Session = Depends(get_db),
):
    return conversation_service.create_conversation(db, agent_id, data)


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    success = conversation_service.delete_conversation(db, conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"ok": True}
