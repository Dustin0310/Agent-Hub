from sqlalchemy.orm import Session
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.conversation import ConversationCreate


def list_conversations(db: Session, agent_id: int) -> list[Conversation]:
    return (
        db.query(Conversation)
        .filter(Conversation.agent_id == agent_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def create_conversation(db: Session, agent_id: int, data: ConversationCreate | None = None) -> Conversation:
    title = data.title if data and data.title else "New Conversation"
    conv = Conversation(agent_id=agent_id, title=title)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def get_conversation(db: Session, conversation_id: int) -> Conversation | None:
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()


def delete_conversation(db: Session, conversation_id: int) -> bool:
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        return False
    db.delete(conv)
    db.commit()
    return True


def list_messages(db: Session, conversation_id: int) -> list[Message]:
    return (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )


def create_message(db: Session, conversation_id: int, role: str, content: str, tool_calls: list | None = None, extra_data: dict | None = None) -> Message:
    msg = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        tool_calls=tool_calls,
        extra_data=extra_data,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg
