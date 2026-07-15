"""
Configuration module for Nandi application
"""
from pydantic import field_validator
from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    # Application
    app_name: str = "Nandi - Model Governance Platform"
    app_version: str = "1.0.0"
    debug: bool = os.getenv("DEBUG", "False") == "True"
    
    # Server
    server_host: str = os.getenv("SERVER_HOST", "0.0.0.0")
    server_port: int = int(os.getenv("SERVER_PORT", "5001"))
    
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./nandi.db"  # SQLite for development, change to PostgreSQL for production
    )
    
    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480  # 8 hours
    
    # File Upload
    upload_dir: str = os.getenv("UPLOAD_DIR", "./uploads")
    max_upload_size: int = 100 * 1024 * 1024  # 100MB
    
    # Testing
    test_db_url: str = "sqlite:///:memory:"

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value):
        """Accept boolean flags and common deployment environment labels."""
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "production", "prod", "false", "0", "off", "no"}:
                return False
            if normalized in {"development", "develop", "dev", "debug", "true", "1", "on", "yes"}:
                return True
        return value
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
