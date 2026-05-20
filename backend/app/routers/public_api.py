"""
公开 API — 兼容 OpenAI Chat Completions 格式
外部通过 Bearer Token 认证访问
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from sse_starlette.sse import EventSourceResponse

from app.database import get_db
from app.middleware.auth import get_current_token
from app.models.access_token import AccessToken
from app.models.agent import Agent
from app.models.conversation import Conversation
from app.services import chat_service, conversation_service

router = APIRouter()


# ── Request / Response schemas ──

class ChatMessage(BaseModel):
    role: str  # user / assistant / system
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = ""  # 对应 agent id 或 agent name
    messages: list[ChatMessage]
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False


class ChatCompletionChoice(BaseModel):
    index: int = 0
    message: ChatMessage
    finish_reason: str = "stop"


class ChatCompletionUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: list[ChatCompletionChoice]
    usage: ChatCompletionUsage


# ── Helpers ──

def _resolve_agent(db: Session, model: str) -> Agent:
    """根据 model 参数找到对应 Agent"""
    agent = None
    # 先尝试 ID
    try:
        agent = db.query(Agent).filter(Agent.id == int(model), Agent.is_active == True).first()
    except (ValueError, TypeError):
        pass
    # 再尝试 name
    if not agent:
        agent = db.query(Agent).filter(Agent.name == model, Agent.is_active == True).first()
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent '{model}' not found")
    return agent


# ── Endpoints ──

@router.post("/v1/chat/completions")
async def chat_completions(
    req: ChatCompletionRequest,
    token: AccessToken = Depends(get_current_token),
    db: Session = Depends(get_db),
):
    """OpenAI 兼容的 Chat Completions 端点"""
    if "chat" not in (token.permissions or ""):
        raise HTTPException(status_code=403, detail="Token does not have 'chat' permission")

    agent = _resolve_agent(db, req.model)

    # 取最后一条 user message
    user_messages = [m for m in req.messages if m.role == "user"]
    if not user_messages:
        raise HTTPException(status_code=400, detail="No user message found")
    content = user_messages[-1].content

    # 自动创建或复用会话
    import hashlib, time
    conv_key = f"api_{token.id}_{agent.id}"
    conv_hash = hashlib.md5(conv_key.encode()).hexdigest()[:8]

    # 查找已有的 API 会话
    conv = db.query(Conversation).filter(
        Conversation.agent_id == agent.id,
        Conversation.title == f"[API] {conv_hash}",
    ).first()

    if not conv:
        conv = conversation_service.create_conversation(
            db, agent_id=agent.id, title=f"[API] {conv_hash}"
        )

    if req.stream:
        # SSE 流式
        import json, time as _time
        def event_generator():
            for chunk in chat_service.stream_chat(db, conv.id, content):
                # stream_chat yields plain JSON strings or "[DONE]"
                if chunk == "[DONE]":
                    yield "data: [DONE]\n\n"
                    continue
                try:
                    data = json.loads(chunk)
                    if "error" in data:
                        continue
                    # Only forward content events, skip stage/tool events
                    if data.get("type") in ("stage", "tool_call", "tool_result"):
                        continue
                    delta_content = data.get("content", "")
                    if not delta_content:
                        continue
                    chunk_resp = {
                        "id": f"chatcmpl-{conv.id}",
                        "object": "chat.completion.chunk",
                        "created": int(_time.time()),
                        "model": agent.name,
                        "choices": [{
                            "index": 0,
                            "delta": {"content": delta_content},
                            "finish_reason": None,
                        }],
                    }
                    yield f"data: {json.dumps(chunk_resp, ensure_ascii=False)}\n\n"
                except json.JSONDecodeError:
                    continue
        return EventSourceResponse(event_generator())
    else:
        # 非流式 — 收集完整响应
        full_content = ""
        for chunk in chat_service.stream_chat(db, conv.id, content):
            if chunk == "[DONE]":
                break
            try:
                import json
                data = json.loads(chunk)
                if data.get("type") in ("stage", "tool_call", "tool_result"):
                    continue
                full_content += data.get("content", "")
            except json.JSONDecodeError:
                continue

        import time as _time, uuid
        return ChatCompletionResponse(
            id=f"chatcmpl-{uuid.uuid4().hex[:8]}",
            created=int(_time.time()),
            model=agent.name,
            choices=[
                ChatCompletionChoice(
                    message=ChatMessage(role="assistant", content=full_content)
                )
            ],
            usage=ChatCompletionUsage(
                completion_tokens=len(full_content) // 4,
                total_tokens=len(content) // 4 + len(full_content) // 4,
            ),
        )


@router.get("/v1/agents")
async def list_agents_api(
    token: AccessToken = Depends(get_current_token),
    db: Session = Depends(get_db),
):
    """列出可用 Agent"""
    if "agents" not in (token.permissions or "chat"):
        raise HTTPException(status_code=403, detail="Token does not have 'agents' permission")

    agents = db.query(Agent).filter(Agent.is_active == True).all()
    return {
        "object": "list",
        "data": [
            {
                "id": str(a.id),
                "name": a.name,
                "domain": a.template.domain if a.template else None,
                "skills": a.enabled_skills or [],
                "tools": a.enabled_tools or [],
            }
            for a in agents
        ],
    }


@router.get("/v1/models")
async def list_models_api(
    token: AccessToken = Depends(get_current_token),
    db: Session = Depends(get_db),
):
    """列出可用模型 (OpenAI /v1/models 兼容)"""
    agents = db.query(Agent).filter(Agent.is_active == True).all()
    return {
        "object": "list",
        "data": [
            {
                "id": str(a.id),
                "object": "model",
                "created": int(a.created_at.timestamp()) if a.created_at else 0,
                "owned_by": "agent-hub",
            }
            for a in agents
        ],
    }
