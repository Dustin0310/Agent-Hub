from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import SessionLocal

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables & seed templates
    try:
        from app.database import Base, engine
        Base.metadata.create_all(bind=engine)

        from app.services.agent_template_service import seed_templates
        db = SessionLocal()
        try:
            seed_templates(db)
        finally:
            db.close()
    except Exception as e:
        print(f"[Startup] Database init warning: {e}")
    yield


app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok", "app": settings.APP_NAME}


# Register routers
from app.routers import api_keys, agent_templates, agents, conversations, chat, access_tokens, public_api, stats

app.include_router(stats.router, prefix="/api", tags=["Stats"])
app.include_router(api_keys.router, prefix="/api/api-keys", tags=["API Keys"])
app.include_router(agent_templates.router, prefix="/api/agent-templates", tags=["Agent Templates"])
app.include_router(agents.router, prefix="/api/agents", tags=["Agents"])
app.include_router(conversations.router, prefix="/api", tags=["Conversations"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(access_tokens.router, prefix="/api/access-tokens", tags=["Access Tokens"])
app.include_router(public_api.router, tags=["Public API"])
