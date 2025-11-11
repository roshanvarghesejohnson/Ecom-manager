"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""
    
    app_name: str = "Amazon Profitability Tracker"
    database_url: str = "sqlite:///./app.db"
    upload_dir: str = "./uploads"
    max_upload_size: int = 52428800  # 50MB
    cors_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    class Config:
        env_file = ".env"


settings = Settings()


