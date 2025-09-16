from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # API Configuration
    app_name: str = "AI Resume Reviewer"
    version: str = "1.0.0"
    debug: bool = True
    
    # OpenAI Configuration
    openai_api_key: str
    
    # File Configuration
    max_file_size: int = 10485760  # 10MB
    allowed_file_types: List[str] = [".pdf", ".docx", ".doc"]
    upload_dir: str = "uploads"
    
    # CORS Configuration
    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"]
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()