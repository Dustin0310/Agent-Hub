from sqlalchemy.orm import Session
from langchain_core.messages import AIMessage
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

        # Stream response using 'messages' mode for better streaming control
        # This gives us individual message deltas instead of full state snapshots
        full_response = ""
        config = {"configurable": {"thread_id": str(conversation_id)}}

        # Track which node produced the last output to filter internal planning messages
        # for planner_executor pattern, only stream executor and summarizer outputs
        is_planner_executor = template.execution_pattern == "planner_executor"

        try:
            for event in graph.stream(
                {"messages": messages},
                config=config,
                stream_mode="updates",
            ):
                # event is a dict: {node_name: {state_updates}}
                if not isinstance(event, dict):
                    continue

                for node_name, state_update in event.items():
                    # For planner_executor: skip planner/replan internal messages
                    if is_planner_executor and node_name in ("planner", "replan"):
                        continue

                    # Extract new messages from state update
                    new_messages = state_update.get("messages", [])
                    for msg in new_messages:
                        if not hasattr(msg, "content") or not msg.content:
                            continue
                        # Only stream AI (assistant) messages
                        if not isinstance(msg, AIMessage):
                            continue
                        # Skip tool call messages (handled separately)
                        if hasattr(msg, "tool_calls") and msg.tool_calls and not msg.content:
                            continue

                        content = msg.content
                        if content and content != full_response:
                            # Stream only the new part
                            if content.startswith(full_response):
                                new_part = content[len(full_response):]
                            else:
                                new_part = content
                            if new_part:
                                full_response = content
                                yield f"data: {json.dumps({'content': new_part})}\n\n"
        except Exception as stream_err:
            # Fallback: try stream_mode="values" if "updates" is not supported
            from langchain_core.messages import AIMessage as AIMsg
            for event in graph.stream(
                {"messages": messages},
                config=config,
                stream_mode="values",
            ):
                if "messages" in event and event["messages"]:
                    last_msg = event["messages"][-1]
                    if isinstance(last_msg, AIMsg) and last_msg.content:
                        content = last_msg.content
                        if content and content != full_response:
                            if content.startswith(full_response):
                                new_part = content[len(full_response):]
                            else:
                                new_part = content
                            if new_part:
                                full_response = content
                                yield f"data: {json.dumps({'content': new_part})}\n\n"

        # Save assistant message
        if full_response:
            create_message(db, conversation_id, "assistant", full_response)

    except Exception as e:
        error_msg = str(e)
        yield f"data: {json.dumps({'error': error_msg})}\n\n"

    yield "data: [DONE]\n\n"
