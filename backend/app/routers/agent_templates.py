from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.agent_template import AgentTemplateResponse
from app.services import agent_template_service

router = APIRouter()


@router.get("", response_model=list[AgentTemplateResponse])
async def list_templates(db: Session = Depends(get_db)):
    return agent_template_service.list_templates(db)


@router.get("/{template_id}", response_model=AgentTemplateResponse)
async def get_template(template_id: int, db: Session = Depends(get_db)):
    template = agent_template_service.get_template(db, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template
