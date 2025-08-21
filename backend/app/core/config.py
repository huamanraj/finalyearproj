import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Configuration
    API_V1_STR: str = "/api"
    PROJECT_NAME: str = "Video Dubbing Pipeline"
    VERSION: str = "1.0.0"
    
    # File Storage Configuration
    MODELS_PATH: str = os.getenv("MODELS_PATH", "./models")
    TEMP_FILES_PATH: str = os.getenv("TEMP_FILES_PATH", "./temp_files")
    OUTPUT_FILES_PATH: str = os.getenv("OUTPUT_FILES_PATH", "./output_files")
    
    # File Upload Configuration
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "500"))
    ALLOWED_VIDEO_FORMATS: List[str] = os.getenv("ALLOWED_VIDEO_FORMATS", "mp4,avi,mov,mkv").split(",")
    
    # Redis Configuration
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # CORS Configuration
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()