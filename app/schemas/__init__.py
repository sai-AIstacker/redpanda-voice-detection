"""Request and Response Schemas"""
from .request import VoiceDetectionRequest
from .response import VoiceDetectionResponse, ErrorResponse

__all__ = ["VoiceDetectionRequest", "VoiceDetectionResponse", "ErrorResponse"]
