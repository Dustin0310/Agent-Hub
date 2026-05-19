from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "AgentHub"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./agent_hub.db"
    ENCRYPTION_KEY: str = "D0tO7-BA_Lb1gJOdbc18ofC7B5JnFAVbUfSe9eS11vU="
    FRONTEND_URL: str = "http://localhost:5173"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
