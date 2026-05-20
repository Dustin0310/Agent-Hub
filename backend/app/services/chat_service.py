from sqlalchemy.orm import Session
from langchain_core.messages import AIMessage, AIMessageChunk, ToolMessage
from app.models.agent import Agent
from app.models.api_key import LLMApiKey
from app.models.message import Message
from app.services.api_key_service import decrypt_key
from app.services.conversation_service import create_message, list_messages
from typing import AsyncGenerator
import json


def _sse(data: dict) -> str:
    """Format a dict as SSE data (ensure_ascii=False for readable Chinese)."""
    return json.dumps(data, ensure_ascii=False)


# Map LangGraph node names to user-friendly Chinese stage labels
_NODE_STAGE_MAP: dict[str, dict] = {
    "planner": {"stage": "thinking", "label": "分析规划中"},
    "plan": {"stage": "thinking", "label": "分析规划中"},
    "replan": {"stage": "thinking", "label": "重新规划中"},
    "executor": {"stage": "executing", "label": "执行任务中"},
    "execute": {"stage": "executing", "label": "执行任务中"},
    "tools": {"stage": "tool_call", "label": "调用工具中"},
    "agent": {"stage": "thinking", "label": "思考中"},
    "summarizer": {"stage": "summarizing", "label": "总结输出中"},
    "continue_node": {"stage": "executing", "label": "执行任务中"},
}


async def stream_chat(
    db: Session,
    conversation_id: int,
    user_content: str,
) -> AsyncGenerator[str, None]:
    """Stream chat response using LangGraph agent with token-level streaming.

    Yields plain strings that sse_starlette.EventSourceResponse will
    automatically wrap as ``data: <content>\\n\\n``.
    """
    # Save user message
    create_message(db, conversation_id, "user", user_content)

    # Get conversation and agent info
    from app.models.conversation import Conversation
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        yield _sse({"error": "Conversation not found"})
        return

    agent = db.query(Agent).filter(Agent.id == conv.agent_id).first()
    if not agent:
        yield _sse({"error": "Agent not found"})
        return

    # Get template and API key
    template = agent.template
    api_key_record = db.query(LLMApiKey).filter(LLMApiKey.id == agent.api_key_id).first()

    if not api_key_record:
        yield _sse({"error": "No API key configured for this agent"})
        return

    decrypted_key = decrypt_key(api_key_record.encrypted_key)

    # Get database connections for this agent
    db_connections = []
    if agent.database_ids:
        try:
            from app.services.database_config_service import get_connection_info
            for db_id in agent.database_ids:
                conn_info = get_connection_info(db, db_id)
                if conn_info:
                    db_connections.append(conn_info)
        except Exception as e:
            print(f"[Chat] Failed to load database connections: {e}")

    # Build system prompt
    system_prompt = template.preset_system_prompt or ""
    if agent.custom_prompt:
        system_prompt = system_prompt + "\n\n" + agent.custom_prompt

    # RAG: Inject knowledge base context
    if agent.knowledge_base_ids:
        try:
            from app.services.knowledge_base_service import retrieve_context
            rag_results = retrieve_context(db, agent.knowledge_base_ids, user_content)
            if rag_results:
                context_parts = [r.content for r in rag_results]
                rag_context = "\n\n---\n\n".join(context_parts)
                system_prompt += (
                    "\n\n## Retrieved Knowledge Context\n\n"
                    "The following information was retrieved from the knowledge base "
                    "and may be relevant to the user's query. Use this context to inform "
                    "your response when applicable:\n\n"
                    f"{rag_context}"
                )
        except Exception as e:
            print(f"[RAG] Retrieval failed: {e}")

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
            db_connections=db_connections,
        )

        full_response = ""
        config = {"configurable": {"thread_id": str(conversation_id)}}
        is_planner_executor = template.execution_pattern == "planner_executor"

        # Track stage state
        prev_stage = None

        # Use dual stream_mode: "updates" for node-stage tracking + "messages" for token-level streaming
        # When using list stream_mode, each event is a tuple: (mode_name, event_data)
        try:
            stream = graph.stream(
                {"messages": messages},
                config=config,
                stream_mode=["updates", "messages"],
            )

            for mode, event in stream:
                # --- Token-level streaming from "messages" mode ---
                if mode == "messages":
                    # event is (message_chunk, metadata)
                    if not isinstance(event, tuple) or len(event) < 2:
                        continue
                    chunk, metadata = event[0], event[1]

                    # Only stream AI message chunks with content
                    if isinstance(chunk, AIMessageChunk):
                        token = chunk.content
                        if token and isinstance(token, str):
                            full_response += token
                            yield _sse({"content": token})

                        # Handle tool_calls in chunks (for streaming tool call info)
                        if hasattr(chunk, "tool_calls") and chunk.tool_calls:
                            for tc in chunk.tool_calls:
                                if tc.get("name"):
                                    yield _sse({
                                        "type": "tool_call",
                                        "tool_name": tc["name"],
                                        "tool_args": tc.get("args", {}),
                                    })

                    # Handle ToolMessage results
                    elif isinstance(chunk, ToolMessage):
                        yield _sse({
                            "type": "tool_result",
                            "tool_name": chunk.name or "unknown",
                            "result": chunk.content[:500] if chunk.content else "",
                        })

                # --- Node-level stage tracking from "updates" mode ---
                elif mode == "updates":
                    if not isinstance(event, dict):
                        continue
                    for node_name, state_update in event.items():
                        # Emit stage event when entering a new node
                        stage_info = _NODE_STAGE_MAP.get(node_name)
                        if stage_info:
                            current_stage_key = stage_info["stage"]
                            if current_stage_key != prev_stage:
                                prev_stage = current_stage_key
                                yield _sse({
                                    "type": "stage",
                                    "stage": stage_info["stage"],
                                    "label": stage_info["label"],
                                })

                        # For planner_executor: detect tool calls from completed nodes
                        if is_planner_executor and node_name in ("planner", "replan"):
                            continue

                        # Also handle ToolMessage from updates (in case messages mode misses some)
                        new_messages = state_update.get("messages", [])
                        for msg in new_messages:
                            if isinstance(msg, ToolMessage):
                                yield _sse({
                                    "type": "tool_result",
                                    "tool_name": msg.name or "unknown",
                                    "result": msg.content[:500] if msg.content else "",
                                })

        except TypeError:
            # Fallback: if dual stream_mode not supported, use "updates" only
            for event in graph.stream(
                {"messages": messages},
                config=config,
                stream_mode="updates",
            ):
                if not isinstance(event, dict):
                    continue
                for node_name, state_update in event.items():
                    stage_info = _NODE_STAGE_MAP.get(node_name)
                    if stage_info:
                        current_stage_key = stage_info["stage"]
                        if current_stage_key != prev_stage:
                            prev_stage = current_stage_key
                            yield _sse({
                                "type": "stage",
                                "stage": stage_info["stage"],
                                "label": stage_info["label"],
                            })

                    if is_planner_executor and node_name in ("planner", "replan"):
                        continue

                    new_messages = state_update.get("messages", [])
                    for msg in new_messages:
                        if isinstance(msg, AIMessage) and hasattr(msg, "tool_calls") and msg.tool_calls:
                            for tc in msg.tool_calls:
                                yield _sse({
                                    "type": "tool_call",
                                    "tool_name": tc.get("name", "unknown"),
                                    "tool_args": tc.get("args", {}),
                                })

                        if isinstance(msg, ToolMessage):
                            yield _sse({
                                "type": "tool_result",
                                "tool_name": msg.name or "unknown",
                                "result": msg.content[:500] if msg.content else "",
                            })

                        if not hasattr(msg, "content") or not msg.content:
                            continue
                        if not isinstance(msg, AIMessage):
                            continue
                        if hasattr(msg, "tool_calls") and msg.tool_calls and not msg.content:
                            continue

                        content = msg.content
                        if content and content != full_response:
                            if content.startswith(full_response):
                                new_part = content[len(full_response):]
                            else:
                                new_part = content
                            if new_part:
                                full_response = content
                                yield _sse({"content": new_part})

        # Save assistant message
        if full_response:
            create_message(db, conversation_id, "assistant", full_response)

    except Exception as e:
        error_msg = str(e)
        # Simplify common LLM errors for better UX
        if "401" in error_msg or "Incorrect API key" in error_msg or "invalid_api_key" in error_msg:
            friendly = "API Key 无效或已过期，请在模型配置中检查或测试密钥"
        elif "404" in error_msg or "model_not_found" in error_msg:
            friendly = f"模型 {api_key_record.model_name} 不存在或不可用，请检查模型配置"
        elif "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            friendly = "模型调用超时，请检查网络连接和 Base URL 配置"
        elif "429" in error_msg or "rate_limit" in error_msg.lower():
            friendly = "API 调用频率超限，请稍后再试"
        else:
            friendly = error_msg
        yield _sse({"error": friendly})

    yield "[DONE]"
