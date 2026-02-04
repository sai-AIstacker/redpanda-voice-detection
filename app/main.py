"""Main FastAPI Application"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from .config import settings
from .auth import verify_api_key
from .schemas import VoiceDetectionRequest, VoiceDetectionResponse, ErrorResponse
from .utils import (
    download_audio,
    decode_base64_audio,
    convert_mp3_to_wav,
    load_audio_with_librosa,
    cleanup_temp_files,
    AudioProcessingError
)
from .models import detect_ai_voice

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting AI Voice Detection API")
    try:
        settings.validate()
        logger.info(f"API Key configured: {bool(settings.API_KEY)}")
        logger.info(f"Temp directory: {settings.TEMP_DIR}")
    except Exception as e:
        logger.error(f"Configuration validation failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Voice Detection API")


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Multi-language AI voice detection API supporting Tamil, English, Hindi, Malayalam, and Telugu",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)


# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """Handle request validation errors"""
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": f"Invalid request: {str(exc)}"}
    )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle all uncaught exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error occurred during processing"}
    )


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.post(
    "/api/v1/voice-detection",
    response_model=VoiceDetectionResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    },
    summary="Detect AI-generated voice",
    description="Analyze audio to determine if it's AI-generated or human speech"
)
async def detect_voice(
    request: VoiceDetectionRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Voice detection endpoint
    
    Accepts audio via URL or base64 encoding, processes it, and returns
    classification result with confidence score and explanation.
    """
    mp3_path = None
    wav_path = None
    
    try:
        # Validate that exactly one audio source is provided
        try:
            request.validate_one_audio_source()
        except ValueError as e:
            logger.warning(f"Invalid request: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        
        # Step 1: Get audio file (download or decode)
        logger.info("Processing audio input")
        
        if request.audio_url:
            logger.info(f"Downloading audio from URL: {request.audio_url[:100]}")
            mp3_path = await download_audio(request.audio_url)
        else:
            logger.info("Decoding base64 audio")
            mp3_path = await decode_base64_audio(request.audio_base64)
        
        logger.info(f"Audio saved to: {mp3_path}")
        
        # Step 2: Convert MP3 to WAV
        logger.info("Converting MP3 to WAV")
        wav_path = convert_mp3_to_wav(mp3_path)
        logger.info(f"WAV file created: {wav_path}")
        
        # Step 3: Load audio with librosa
        logger.info("Loading audio waveform")
        waveform, sample_rate = load_audio_with_librosa(wav_path)
        logger.info(f"Audio loaded: {len(waveform)} samples at {sample_rate}Hz")
        
        # Step 4: Run detection
        logger.info("Running AI voice detection")
        classification, confidence, explanation = detect_ai_voice(
            waveform, 
            sample_rate,
            request.language
        )
        logger.info(f"Detection result: {classification} (confidence: {confidence:.2f})")
        
        # Step 5: Return response
        response = VoiceDetectionResponse(
            classification=classification,
            confidence=confidence,
            explanation=explanation
        )
        
        return response
        
    except AudioProcessingError as e:
        logger.error(f"Audio processing error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Audio processing failed: {str(e)}"
        )
    
    except HTTPException:
        raise
    
    except Exception as e:
        logger.error(f"Unexpected error during voice detection: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing the audio"
        )
    
    finally:
        # Always clean up temporary files
        if mp3_path or wav_path:
            logger.debug("Cleaning up temporary files")
            cleanup_temp_files(mp3_path, wav_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
