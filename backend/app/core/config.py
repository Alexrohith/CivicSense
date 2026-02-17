from typing import List
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "CivicSense"

    # ---------------- CORS ----------------
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v):
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        return v

    # ---------------- Database ----------------
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "Alex%40sql"   # @ encoded as %40
    POSTGRES_DB: str = "antigravity"

    SQLALCHEMY_DATABASE_URI: str = (
        "postgresql://postgres:Alex%40sql@localhost/antigravity"
    )

    # ---------------- Security ----------------
    SECRET_KEY: str = "YOUR_SUPER_SECRET_KEY_HERE_CHANGE_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # ---------------- AI Services ----------------
    GEMINI_API_KEY: str = "AIzaSyBDPp7j3sNnhWW4imZt6i2vlQ_JCKXBGzQ"

    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()
