from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse
from app.database import get_db
from app.schemas.message import MessageSend, MessageResponse
from app.services import conversation_service, chat_service

router = APIRouter()


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageResponse])
async def get_messages(conversation_id: int, db: Session = Depends(get_db)):
    conv = conversation_service.get_conversation(db, conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation_service.list_messages(db, conversation_id)


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: int,
    data: MessageSend,
    db: Session = Depends(get_db),
):
    conv = conversation_service.get_conversation(db, conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return EventSourceResponse(
        chat_service.stream_chat(db, conversation_id, data.content)
    )
