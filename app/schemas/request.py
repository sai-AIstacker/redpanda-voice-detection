"""Request schemas for voice detection API"""
from pydantic import BaseModel, Field, validator
from typing import Optional


class VoiceDetectionRequest(BaseModel):
    """Request schema for voice detection endpoint"""
    
    audio_url: Optional[str] = Field(None, description="Public URL to MP3 audio file")
    audio_base64: Optional[str] = Field(None, description="Base64-encoded MP3 audio file")
    language: Optional[str] = Field(None, description="Language code: ta, en, hi, ml, te")
    message: Optional[str] = Field(None, description="Optional message or metadata")
    
    @validator('language')
    def validate_language(cls, v):
        """Validate language code"""
        if v is not None:
            supported = ["ta", "en", "hi", "ml", "te"]
            if v not in supported:
                raise ValueError(f"Language must be one of {supported}")
        return v
    
    @validator('audio_url', 'audio_base64')
    def validate_audio_input(cls, v, values, field):
        """Ensure at least one audio input is provided"""
        # This will be called for both fields, but we need to check after both are set
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "audio_url": "https://example.com/sample.mp3",
                "language": "en",
                "message": "Test audio sample"
            }
        }
    
    def validate_one_audio_source(self):
        """Validate that exactly one audio source is provided"""
        has_url = self.audio_url is not None and len(self.audio_url.strip()) > 0
        has_base64 = self.audio_base64 is not None and len(self.audio_base64.strip()) > 0
        
        if not has_url and not has_base64:
            raise ValueError("Either audio_url or audio_base64 must be provided")
        
        if has_url and has_base64:
            raise ValueError("Only one of audio_url or audio_base64 should be provided")
