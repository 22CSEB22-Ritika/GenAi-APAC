"""
Configuration settings for Multi-Agent Assistant.
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Google Cloud
    google_cloud_project: str = os.getenv("GOOGLE_CLOUD_PROJECT", "")
    google_cloud_location: str = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
    google_genai_use_vertexai: int = int(os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "1"))
    
    # Model
    model_name: str = os.getenv("MODEL_NAME", "gemini-2.5-flash")
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/assistant.db")
    
    # API Server
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # MCP Servers (optional)
    bigquery_mcp_url: Optional[str] = os.getenv("BIGQUERY_MCP_URL")
    maps_mcp_url: Optional[str] = os.getenv("MAPS_MCP_URL")
    maps_api_key: Optional[str] = os.getenv("MAPS_API_KEY")
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent
    data_dir: Path = base_dir / "data"
    
    def ensure_directories(self):
        """Create necessary directories if they don't exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    class Config:
        env_file = ".env"
        extra = "ignore"


# Global settings instance
settings = Settings()
settings.ensure_directories()
