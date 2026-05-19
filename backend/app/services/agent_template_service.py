from sqlalchemy.orm import Session
from app.models.agent_template import AgentTemplate
from app.schemas.agent_template import AgentTemplateResponse


def list_templates(db: Session) -> list[AgentTemplate]:
    return db.query(AgentTemplate).filter(AgentTemplate.is_active == True).order_by(AgentTemplate.created_at.desc()).all()


def get_template(db: Session, template_id: int) -> AgentTemplate | None:
    return db.query(AgentTemplate).filter(AgentTemplate.id == template_id).first()


def create_template(db: Session, data: dict) -> AgentTemplate:
    template = AgentTemplate(**data)
    db.add(template)
    db.commit()
    db.refresh(template)
    return template


def seed_templates(db: Session) -> None:
    """Seed preset agent templates if they don't exist."""
    existing = db.query(AgentTemplate).count()
    if existing > 0:
        return

    templates = [
        {
            "name": "数据分析智能体",
            "domain": "data_analysis",
            "description": "专业的数据分析助手，能够理解业务数据、执行查询、生成图表和洞察。支持多步骤规划执行，适合复杂的数据分析任务。",
            "execution_pattern": "planner_executor",
            "preset_system_prompt": "你是一个专业的数据分析智能体。你的任务是帮助用户分析数据、生成洞察、回答数据相关问题。\n\n## 工作流程\n1. 理解用户的数据分析需求\n2. 制定分析计划\n3. 逐步执行分析步骤\n4. 总结并呈现结果\n\n## 注意事项\n- 始终基于数据回答问题\n- 如果数据不足，主动提出需要补充的信息\n- 使用工具查询数据库时，注意SQL安全性\n- 结果呈现要清晰、有结构",
            "preset_rag_config": None,
            "available_skills": [
                {"id": "data_query", "name": "数据查询", "description": "理解自然语言查询意图，转化为SQL查询"},
                {"id": "data_summary", "name": "数据摘要", "description": "自动生成数据集摘要统计"},
                {"id": "anomaly_detection", "name": "异常检测", "description": "检测数据中的异常值和离群点"},
            ],
            "available_tools": [
                {"id": "database_query", "name": "数据库查询", "description": "执行SQL查询并返回结果"},
                {"id": "chart_generator", "name": "图表生成", "description": "生成数据可视化图表"},
            ],
            "icon": "bar-chart-2",
        },
        {
            "name": "通用对话智能体",
            "domain": "general",
            "description": "通用对话助手，适用于日常问答、知识查询、文本处理等场景。使用ReAct模式，逐步推理和行动。",
            "execution_pattern": "react",
            "preset_system_prompt": "你是一个智能对话助手。你可以回答用户的问题，进行推理，并在需要时使用工具获取信息。\n\n## 原则\n- 准确回答用户问题\n- 不确定时主动说明\n- 合理使用可用工具\n- 保持友好专业的语气",
            "preset_rag_config": None,
            "available_skills": [
                {"id": "brainstorming", "name": "头脑风暴", "description": "围绕主题进行创意发想"},
            ],
            "available_tools": [
                {"id": "web_search", "name": "网络搜索", "description": "搜索互联网获取信息"},
            ],
            "icon": "message-circle",
        },
    ]

    for t in templates:
        db.add(AgentTemplate(**t))
    db.commit()
