"""Response schemas for voice detection API"""
from pydantic import BaseModel, Field
from typing import Literal


class VoiceDetectionResponse(BaseModel):
    """Success response schema for voice detection"""
    
    classification: Literal["AI_GENERATED", "HUMAN"] = Field(
        ..., 
        description="Classification result"
    )
    confidence: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Confidence score between 0.0 and 1.0"
    )
    explanation: str = Field(
        ..., 
        description="Human-readable explanation of the classification"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "classification": "AI_GENERATED",
                "confidence": 0.87,
                "explanation": "The audio exhibits spectral patterns consistent with synthetic voice generation"
            }
        }


class ErrorResponse(BaseModel):
    """Error response schema"""
    
    detail: str = Field(..., description="Error message")
    
    class Config:
        schema_extra = {
            "example": {
                "detail": "Invalid or missing API key"
            }
        }
