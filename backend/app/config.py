import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # App Config
    APP_NAME: str = "Realtime AI Backend"
    DEBUG: bool = False
    CORS_ORIGINS: list[str] = ["*"] # Production: ["https://myapp.com"]
    
    # Database (Supabase)
    SUPABASE_URL: str
    SUPABASE_KEY: str
    
    # LLM Provider (Gemini via OpenAI compat)
    GEMINI_API_KEY: str
    LLM_MODEL: str
    # Optional: Internal Tool Config
    INTERNAL_DATA_SOURCE_URL: str = "https://api.example.com/data"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()
