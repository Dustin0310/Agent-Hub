from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.agent import Agent
from app.models.agent_template import AgentTemplate
from app.models.api_key import LLMApiKey
from app.models.conversation import Conversation

router = APIRouter()


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    return {
        "agent_count": db.query(func.count(Agent.id)).scalar() or 0,
        "template_count": db.query(func.count(AgentTemplate.id)).filter(
            AgentTemplate.is_active == True
        ).scalar() or 0,
        "api_key_count": db.query(func.count(LLMApiKey.id)).filter(
            LLMApiKey.is_active == True
        ).scalar() or 0,
        "conversation_count": db.query(func.count(Conversation.id)).scalar() or 0,
    }
