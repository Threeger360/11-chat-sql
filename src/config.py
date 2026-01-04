"""
config.py
Configurações do Chat with SQL.
"""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Configurações do Chat with SQL."""
    
    # API Keys
    openai_api_key: str = Field(default="", description="OpenAI API Key")
    
    # Modelo
    default_model: str = Field(default="gpt-4o-mini")
    temperature: float = Field(default=0.0)
    
    # Database
    database_path: str = Field(default="./data/sample.db")
    database_type: str = Field(default="sqlite")
    
    # Limites
    max_results: int = Field(default=100)
    query_timeout: int = Field(default=30)
    
    # Logging
    log_level: str = Field(default="INFO")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
