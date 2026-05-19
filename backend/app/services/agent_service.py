from sqlalchemy.orm import Session
from app.models.agent import Agent
from app.schemas.agent import AgentCreate, AgentUpdate


def list_agents(db: Session) -> list[Agent]:
    return db.query(Agent).order_by(Agent.updated_at.desc()).all()


def get_agent(db: Session, agent_id: int) -> Agent | None:
    return db.query(Agent).filter(Agent.id == agent_id).first()


def create_agent(db: Session, data: AgentCreate) -> Agent:
    agent = Agent(
        name=data.name,
        template_id=data.template_id,
        custom_prompt=data.custom_prompt,
        enabled_skills=data.enabled_skills or [],
        enabled_tools=data.enabled_tools or [],
        api_key_id=data.api_key_id,
        knowledge_base_ids=data.knowledge_base_ids or [],
        database_ids=data.database_ids or [],
        business_knowledge_ids=data.business_knowledge_ids or [],
        semantic_model_ids=data.semantic_model_ids or [],
        config=data.config or {},
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


def update_agent(db: Session, agent_id: int, data: AgentUpdate) -> Agent | None:
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        return None

    update_fields = [
        "name", "custom_prompt", "enabled_skills", "enabled_tools",
        "api_key_id", "knowledge_base_ids", "database_ids",
        "business_knowledge_ids", "semantic_model_ids", "config", "is_active"
    ]
    for field in update_fields:
        value = getattr(data, field, None)
        if value is not None:
            setattr(agent, field, value)

    db.commit()
    db.refresh(agent)
    return agent


def delete_agent(db: Session, agent_id: int) -> bool:
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        return False
    db.delete(agent)
    db.commit()
    return True
