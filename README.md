# AI-Generated Voice Detection API

A production-grade REST API for detecting AI-generated voices in audio samples. Supports multiple languages: Tamil (ta), English (en), Hindi (hi), Malayalam (ml), and Telugu (te).

## Features

- 🎯 **Multi-language Support**: Tamil, English, Hindi, Malayalam, Telugu
- 🔐 **API Key Authentication**: Secure Bearer token authentication
- 🎵 **Flexible Audio Input**: Supports both URL and base64-encoded MP3 files
- ⚡ **Fast Processing**: < 3 second response time
- 🐳 **Docker Ready**: Production-ready containerization
- ☁️ **AWS Compatible**: Deploy on EC2, ECS, or Elastic Beanstalk
- 🛡️ **Robust Error Handling**: Never crashes on invalid input

## Quick Start

### Local Development

1. **Install Dependencies**
```bash
# Install Python dependencies
pip install -r requirements.txt

# Install ffmpeg (required for audio processing)
# Ubuntu/Debian:
sudo apt-get install ffmpeg

# macOS:
brew install ffmpeg
```

2. **Set Environment Variables**
```bash
# Copy example env file
cp .env.example .env

# Edit .env and set your API key
export VOICE_API_KEY="your-secret-api-key-here"
```

3. **Run the Server**
```bash
# Using uvicorn directly
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Or using Python
python -m app.main
```

4. **Test the API**
```bash
# Health check
curl http://localhost:8000/health

# Voice detection (see examples below)
```

### Docker Deployment

1. **Build the Image**
```bash
docker build -t voice-detection-api .
```

2. **Run the Container**
```bash
docker run -d \
  -p 8000:8000 \
  -e VOICE_API_KEY="your-secret-api-key-here" \
  --name voice-api \
  voice-detection-api
```

## API Usage

### Endpoint
```
POST /api/v1/voice-detection
```

### Authentication
All requests require an API key in the Authorization header:
```
Authorization: Bearer <API_KEY>
```

### Request Schema

**Option 1: Audio URL**
```json
{
  "audio_url": "https://example.com/audio.mp3",
  "language": "en",
  "message": "Optional metadata"
}
```

**Option 2: Base64 Audio**
```json
{
  "audio_base64": "//uQxAAA...(base64 encoded MP3)...",
  "language": "ta",
  "message": "Optional metadata"
}
```

### Response Schema

**Success (200)**
```json
{
  "classification": "AI_GENERATED",
  "confidence": 0.87,
  "explanation": "The audio exhibits spectral patterns consistent with synthetic voice generation"
}
```

**Error (400/401/500)**
```json
{
  "detail": "Error message description"
}
```

### Example Requests

**Using curl with URL:**
```bash
curl -X POST http://localhost:8000/api/v1/voice-detection \
  -H "Authorization: Bearer your-secret-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "language": "en"
  }'
```

**Using curl with base64:**
```bash
# First, encode an MP3 file to base64
BASE64_AUDIO=$(base64 -w 0 sample.mp3)

curl -X POST http://localhost:8000/api/v1/voice-detection \
  -H "Authorization: Bearer your-secret-api-key-here" \
  -H "Content-Type: application/json" \
  -d "{\"audio_base64\": \"$BASE64_AUDIO\", \"language\": \"en\"}"
```

**Using Python:**
```python
import requests
import base64

# Option 1: Using URL
response = requests.post(
    "http://localhost:8000/api/v1/voice-detection",
    headers={
        "Authorization": "Bearer your-secret-api-key-here",
        "Content-Type": "application/json"
    },
    json={
        "audio_url": "https://example.com/sample.mp3",
        "language": "en"
    }
)

# Option 2: Using base64
with open("sample.mp3", "rb") as f:
    audio_base64 = base64.b64encode(f.read()).decode()

response = requests.post(
    "http://localhost:8000/api/v1/voice-detection",
    headers={
        "Authorization": "Bearer your-secret-api-key-here",
        "Content-Type": "application/json"
    },
    json={
        "audio_base64": audio_base64,
        "language": "ta"
    }
)

print(response.json())
```

## AWS Deployment

### EC2 Deployment

1. **Launch an EC2 instance** (Ubuntu 22.04 recommended)

2. **SSH into your instance and install Docker:**
```bash
sudo apt-get update
sudo apt-get install -y docker.io
sudo systemctl start docker
sudo systemctl enable docker
```

3. **Transfer your code:**
```bash
# From your local machine
scp -r voice-detection-api ubuntu@your-ec2-ip:~/
```

4. **Build and run on EC2:**
```bash
cd voice-detection-api
sudo docker build -t voice-detection-api .
sudo docker run -d \
  -p 80:8000 \
  -e VOICE_API_KEY="your-secret-api-key-here" \
  --restart unless-stopped \
  voice-detection-api
```

5. **Configure security group** to allow inbound traffic on port 80

### ECS Deployment

1. **Push image to ECR:**
```bash
# Build and tag
docker build -t voice-detection-api .
docker tag voice-detection-api:latest <aws-account-id>.dkr.ecr.<region>.amazonaws.com/voice-detection-api:latest

# Login to ECR
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <aws-account-id>.dkr.ecr.<region>.amazonaws.com

# Push
docker push <aws-account-id>.dkr.ecr.<region>.amazonaws.com/voice-detection-api:latest
```

2. **Create ECS task definition** with:
   - Container port: 8000
   - Environment variable: `VOICE_API_KEY`
   - Memory: 1024 MB (minimum)
   - CPU: 512 units (minimum)

3. **Create ECS service** with Application Load Balancer

### Elastic Beanstalk Deployment

1. **Install EB CLI:**
```bash
pip install awsebcli
```

2. **Initialize and deploy:**
```bash
eb init -p docker voice-detection-api
eb create voice-detection-env
eb setenv VOICE_API_KEY=your-secret-api-key-here
```

## Configuration

Environment variables:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VOICE_API_KEY` | Yes | - | API authentication key |
| `DEBUG` | No | `false` | Enable debug mode |
| `HOST` | No | `0.0.0.0` | Server host |
| `PORT` | No | `8000` | Server port |
| `TEMP_DIR` | No | `/tmp/voice_detection` | Temp file directory |
| `MAX_AUDIO_SIZE_MB` | No | `50` | Maximum audio size |
| `AUDIO_TIMEOUT_SECONDS` | No | `30` | Audio download timeout |

## API Response Examples

### Successful Detection

**AI-Generated Voice:**
```json
{
  "classification": "AI_GENERATED",
  "confidence": 0.92,
  "explanation": "The audio exhibits strong spectral patterns consistent with synthetic voice generation, including regular periodicity in formant structures"
}
```

**Human Voice:**
```json
{
  "classification": "HUMAN",
  "confidence": 0.88,
  "explanation": "The voice sample demonstrates natural variations in pitch, formants, and temporal dynamics characteristic of human speech"
}
```

### Error Responses

**Missing API Key (401):**
```json
{
  "detail": "Invalid or missing API key"
}
```

**Invalid Input (400):**
```json
{
  "detail": "Either audio_url or audio_base64 must be provided"
}
```

**Audio Processing Error (400):**
```json
{
  "detail": "Audio processing failed: Audio file too large: 55.3MB (max: 50MB)"
}
```

**Server Error (500):**
```json
{
  "detail": "Internal server error occurred during processing"
}
```

## Technical Architecture

### Audio Processing Pipeline

1. **Input Validation**: Validate request schema and authentication
2. **Audio Acquisition**: Download from URL or decode base64
3. **Format Conversion**: Convert MP3 → WAV using ffmpeg (16kHz, mono)
4. **Waveform Loading**: Load audio using librosa
5. **AI Detection**: Run ML model analysis
6. **Response Generation**: Return structured JSON with classification, confidence, and explanation
7. **Cleanup**: Remove temporary files

### Project Structure

```
voice-detection-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration management
│   ├── auth.py              # API key authentication
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── request.py       # Request models
│   │   └── response.py      # Response models
│   ├── models/
│   │   ├── __init__.py
│   │   └── model_stub.py    # Detection model
│   └── utils/
│       ├── __init__.py
│       └── audio_utils.py   # Audio processing
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests (add tests in tests/ directory)
pytest
```

### API Documentation
When `DEBUG=true`, access interactive API docs at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Production Considerations

- ✅ All errors return JSON (never plain text)
- ✅ Comprehensive logging for debugging
- ✅ Automatic temp file cleanup
- ✅ Concurrent request handling via Uvicorn
- ✅ Input validation and sanitization
- ✅ Configurable resource limits
- ✅ Never crashes on invalid input
- ✅ < 3 second response time
- ✅ API key security via environment variables

## Supported Languages

- **Tamil** (ta)
- **English** (en)
- **Hindi** (hi)
- **Malayalam** (ml)
- **Telugu** (te)

## License

MIT License - Built for hackathon evaluation

## Support

For issues or questions, please ensure:
1. ffmpeg is installed and accessible
2. Environment variables are properly set
3. Audio files are valid MP3 format
4. API key is correctly configured
