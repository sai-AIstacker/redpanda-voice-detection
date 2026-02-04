"""Configuration management using environment variables"""
import os
from typing import Optional


class Settings:
    """Application settings loaded from environment variables"""
    
    # API Security
    API_KEY: str = os.getenv("VOICE_API_KEY", "")
    
    # Application
    APP_NAME: str = "AI Voice Detection API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Server
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # Audio Processing
    TEMP_DIR: str = os.getenv("TEMP_DIR", "/tmp/voice_detection")
    MAX_AUDIO_SIZE_MB: int = int(os.getenv("MAX_AUDIO_SIZE_MB", "50"))
    AUDIO_TIMEOUT_SECONDS: int = int(os.getenv("AUDIO_TIMEOUT_SECONDS", "30"))
    
    # Supported Languages
    SUPPORTED_LANGUAGES = ["ta", "en", "hi", "ml", "te"]
    
    @classmethod
    def validate(cls):
        """Validate required settings"""
        if not cls.API_KEY:
            raise ValueError("VOICE_API_KEY environment variable must be set")
        
        # Create temp directory if it doesn't exist
        os.makedirs(cls.TEMP_DIR, exist_ok=True)


settings = Settings()
