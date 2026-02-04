"""Audio processing utilities for voice detection"""
import os
import base64
import tempfile
import subprocess
import requests
import librosa
import numpy as np
from typing import Tuple, Optional
from pathlib import Path
from .config import settings


class AudioProcessingError(Exception):
    """Custom exception for audio processing errors"""
    pass


async def download_audio(url: str) -> str:
    """
    Download audio file from URL
    
    Args:
        url: Public URL to audio file
        
    Returns:
        Path to downloaded file
        
    Raises:
        AudioProcessingError: If download fails
    """
    try:
        # Validate URL
        if not url.startswith(('http://', 'https://')):
            raise AudioProcessingError("Invalid URL: must be http:// or https://")
        
        # Download with timeout
        response = requests.get(
            url, 
            timeout=settings.AUDIO_TIMEOUT_SECONDS,
            stream=True
        )
        response.raise_for_status()
        
        # Check content type
        content_type = response.headers.get('content-type', '').lower()
        if 'audio' not in content_type and 'mpeg' not in content_type and 'mp3' not in content_type:
            # Still proceed as some servers don't set correct content-type
            pass
        
        # Check file size
        content_length = response.headers.get('content-length')
        if content_length:
            size_mb = int(content_length) / (1024 * 1024)
            if size_mb > settings.MAX_AUDIO_SIZE_MB:
                raise AudioProcessingError(
                    f"Audio file too large: {size_mb:.1f}MB (max: {settings.MAX_AUDIO_SIZE_MB}MB)"
                )
        
        # Save to temporary file
        temp_fd, temp_path = tempfile.mkstemp(
            suffix='.mp3', 
            dir=settings.TEMP_DIR
        )
        
        try:
            with os.fdopen(temp_fd, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
        except Exception as e:
            os.unlink(temp_path)
            raise AudioProcessingError(f"Failed to save audio file: {str(e)}")
        
        return temp_path
        
    except requests.RequestException as e:
        raise AudioProcessingError(f"Failed to download audio: {str(e)}")
    except Exception as e:
        raise AudioProcessingError(f"Audio download error: {str(e)}")


async def decode_base64_audio(base64_data: str) -> str:
    """
    Decode base64-encoded audio data
    
    Args:
        base64_data: Base64-encoded MP3 audio
        
    Returns:
        Path to decoded file
        
    Raises:
        AudioProcessingError: If decoding fails
    """
    try:
        # Remove data URI prefix if present
        if ',' in base64_data:
            base64_data = base64_data.split(',', 1)[1]
        
        # Decode base64
        try:
            audio_bytes = base64.b64decode(base64_data, validate=True)
        except Exception as e:
            raise AudioProcessingError(f"Invalid base64 encoding: {str(e)}")
        
        # Check size
        size_mb = len(audio_bytes) / (1024 * 1024)
        if size_mb > settings.MAX_AUDIO_SIZE_MB:
            raise AudioProcessingError(
                f"Audio file too large: {size_mb:.1f}MB (max: {settings.MAX_AUDIO_SIZE_MB}MB)"
            )
        
        # Save to temporary file
        temp_fd, temp_path = tempfile.mkstemp(
            suffix='.mp3',
            dir=settings.TEMP_DIR
        )
        
        try:
            with os.fdopen(temp_fd, 'wb') as f:
                f.write(audio_bytes)
        except Exception as e:
            os.unlink(temp_path)
            raise AudioProcessingError(f"Failed to save decoded audio: {str(e)}")
        
        return temp_path
        
    except AudioProcessingError:
        raise
    except Exception as e:
        raise AudioProcessingError(f"Base64 decode error: {str(e)}")


def convert_mp3_to_wav(mp3_path: str) -> str:
    """
    Convert MP3 to WAV using ffmpeg
    
    Args:
        mp3_path: Path to MP3 file
        
    Returns:
        Path to WAV file
        
    Raises:
        AudioProcessingError: If conversion fails
    """
    try:
        wav_path = mp3_path.replace('.mp3', '.wav')
        
        # Use ffmpeg to convert
        cmd = [
            'ffmpeg',
            '-i', mp3_path,
            '-acodec', 'pcm_s16le',
            '-ar', '16000',  # 16kHz sample rate
            '-ac', '1',      # Mono
            '-y',            # Overwrite output
            wav_path
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            raise AudioProcessingError(
                f"ffmpeg conversion failed: {result.stderr}"
            )
        
        if not os.path.exists(wav_path):
            raise AudioProcessingError("WAV file was not created")
        
        return wav_path
        
    except subprocess.TimeoutExpired:
        raise AudioProcessingError("Audio conversion timed out")
    except Exception as e:
        raise AudioProcessingError(f"Conversion error: {str(e)}")


def load_audio_with_librosa(wav_path: str) -> Tuple[np.ndarray, int]:
    """
    Load audio waveform using librosa
    
    Args:
        wav_path: Path to WAV file
        
    Returns:
        Tuple of (waveform, sample_rate)
        
    Raises:
        AudioProcessingError: If loading fails
    """
    try:
        # Load audio
        waveform, sample_rate = librosa.load(wav_path, sr=None, mono=True)
        
        if waveform is None or len(waveform) == 0:
            raise AudioProcessingError("Audio file is empty or corrupted")
        
        # Validate duration (e.g., between 0.1 and 60 seconds)
        duration = len(waveform) / sample_rate
        if duration < 0.1:
            raise AudioProcessingError(
                f"Audio too short: {duration:.2f}s (minimum: 0.1s)"
            )
        if duration > 60:
            raise AudioProcessingError(
                f"Audio too long: {duration:.2f}s (maximum: 60s)"
            )
        
        return waveform, sample_rate
        
    except Exception as e:
        if isinstance(e, AudioProcessingError):
            raise
        raise AudioProcessingError(f"Failed to load audio: {str(e)}")


def cleanup_temp_files(*file_paths: str):
    """
    Clean up temporary files
    
    Args:
        *file_paths: Paths to files to delete
    """
    for path in file_paths:
        if path and os.path.exists(path):
            try:
                os.unlink(path)
            except Exception:
                pass  # Ignore cleanup errors
