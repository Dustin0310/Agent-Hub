from sqlalchemy.orm import Session
from app.models.agent import Agent
from app.models.api_key import LLMApiKey
from app.models.message import Message
from app.services.api_key_service import decrypt_key
from app.services.conversation_service import create_message, list_messages
from typing import AsyncGenerator
import json


async def stream_chat(
    db: Session,
    conversation_id: int,
    user_content: str,
) -> AsyncGenerator[str, None]:
    """Stream chat response using LangGraph agent."""
    # Save user message
    create_message(db, conversation_id, "user", user_content)

    # Get conversation and agent info
    from app.models.conversation import Conversation
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        yield f"data: {json.dumps({'error': 'Conversation not found'})}\n\n"
        return

    agent = db.query(Agent).filter(Agent.id == conv.agent_id).first()
    if not agent:
        yield f"data: {json.dumps({'error': 'Agent not found'})}\n\n"
        return

    # Get template and API key
    template = agent.template
    api_key_record = db.query(LLMApiKey).filter(LLMApiKey.id == agent.api_key_id).first()

    if not api_key_record:
        yield f"data: {json.dumps({'error': 'No API key configured for this agent'})}\n\n"
        return

    decrypted_key = decrypt_key(api_key_record.encrypted_key)

    # Build system prompt
    system_prompt = template.preset_system_prompt or ""
    if agent.custom_prompt:
        system_prompt = system_prompt + "\n\n" + agent.custom_prompt

    # Get chat history
    history = list_messages(db, conversation_id)
    messages = []
    for msg in history:
        messages.append({"role": msg.role, "content": msg.content})

    # Build agent using LangGraph
    from app.agents.base import build_agent_graph

    try:
        graph = build_agent_graph(
            execution_pattern=template.execution_pattern,
            provider=api_key_record.provider,
            api_key=decrypted_key,
            base_url=api_key_record.base_url,
            model_name=api_key_record.model_name,
            system_prompt=system_prompt,
            enabled_tools=agent.enabled_tools or [],
            enabled_skills=agent.enabled_skills or [],
            domain=template.domain,
        )

        # Stream response
        full_response = ""
        config = {"configurable": {"thread_id": str(conversation_id)}}

        for event in graph.stream(
            {"messages": messages},
            config=config,
            stream_mode="values",
        ):
            if "messages" in event and event["messages"]:
                last_msg = event["messages"][-1]
                if hasattr(last_msg, "content") and last_msg.content:
                    new_content = last_msg.content[len(full_response):]
                    if new_content:
                        full_response = last_msg.content
                        yield f"data: {json.dumps({'content': new_content})}\n\n"

        # Save assistant message
        if full_response:
            create_message(db, conversation_id, "assistant", full_response)

    except Exception as e:
        error_msg = str(e)
        yield f"data: {json.dumps({'error': error_msg})}\n\n"

    yield "data: [DONE]\n\n"
