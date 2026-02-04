"""
Example Python client for AI Voice Detection API
"""
import requests
import base64
import json
from typing import Optional


class VoiceDetectionClient:
    """Client for AI Voice Detection API"""
    
    def __init__(self, base_url: str, api_key: str):
        """
        Initialize client
        
        Args:
            base_url: Base URL of the API (e.g., "http://localhost:8000")
            api_key: API authentication key
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })
    
    def detect_from_url(
        self, 
        audio_url: str, 
        language: Optional[str] = None,
        message: Optional[str] = None
    ) -> dict:
        """
        Detect AI voice from audio URL
        
        Args:
            audio_url: Public URL to MP3 file
            language: Optional language code (ta, en, hi, ml, te)
            message: Optional metadata message
            
        Returns:
            API response dict with classification, confidence, explanation
        """
        payload = {"audio_url": audio_url}
        if language:
            payload["language"] = language
        if message:
            payload["message"] = message
        
        response = self.session.post(
            f"{self.base_url}/api/v1/voice-detection",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def detect_from_file(
        self,
        file_path: str,
        language: Optional[str] = None,
        message: Optional[str] = None
    ) -> dict:
        """
        Detect AI voice from local MP3 file
        
        Args:
            file_path: Path to local MP3 file
            language: Optional language code (ta, en, hi, ml, te)
            message: Optional metadata message
            
        Returns:
            API response dict with classification, confidence, explanation
        """
        with open(file_path, 'rb') as f:
            audio_bytes = f.read()
            audio_base64 = base64.b64encode(audio_bytes).decode()
        
        payload = {"audio_base64": audio_base64}
        if language:
            payload["language"] = language
        if message:
            payload["message"] = message
        
        response = self.session.post(
            f"{self.base_url}/api/v1/voice-detection",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> dict:
        """Check API health status"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()


def main():
    """Example usage"""
    
    # Initialize client
    client = VoiceDetectionClient(
        base_url="http://localhost:8000",
        api_key="your-secret-api-key-here"
    )
    
    # Health check
    print("=== Health Check ===")
    health = client.health_check()
    print(json.dumps(health, indent=2))
    print()
    
    # Example 1: Detect from URL
    print("=== Example 1: Detect from URL (English) ===")
    try:
        result = client.detect_from_url(
            audio_url="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
            language="en",
            message="Test from Python client"
        )
        print(json.dumps(result, indent=2))
    except requests.HTTPError as e:
        print(f"Error: {e}")
        print(e.response.json())
    print()
    
    # Example 2: Detect from URL (Tamil)
    print("=== Example 2: Detect from URL (Tamil) ===")
    try:
        result = client.detect_from_url(
            audio_url="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
            language="ta"
        )
        print(json.dumps(result, indent=2))
    except requests.HTTPError as e:
        print(f"Error: {e}")
        print(e.response.json())
    print()
    
    # Example 3: Detect from local file (if sample.mp3 exists)
    print("=== Example 3: Detect from Local File ===")
    try:
        result = client.detect_from_file(
            file_path="sample.mp3",
            language="en"
        )
        print(json.dumps(result, indent=2))
    except FileNotFoundError:
        print("sample.mp3 not found, skipping")
    except requests.HTTPError as e:
        print(f"Error: {e}")
        print(e.response.json())
    print()
    
    # Example 4: Error handling - invalid language
    print("=== Example 4: Error Test - Invalid Language ===")
    try:
        result = client.detect_from_url(
            audio_url="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
            language="fr"  # Invalid language
        )
        print(json.dumps(result, indent=2))
    except requests.HTTPError as e:
        print(f"Expected error: {e.response.status_code}")
        print(json.dumps(e.response.json(), indent=2))
    print()


if __name__ == "__main__":
    main()
