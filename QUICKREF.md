# AI Voice Detection API - Quick Reference

## 🚀 Quickest Start

```bash
cd voice-detection-api
./quickstart.sh          # Auto-setup
./start_server.sh        # Start server
./examples.sh           # Test API
```

## 📋 API Endpoint

```
POST /api/v1/voice-detection
Authorization: Bearer <API_KEY>
Content-Type: application/json
```

## 📥 Request

```json
{
  "audio_url": "https://example.com/audio.mp3",
  "language": "en"
}
```

## 📤 Response

```json
{
  "classification": "AI_GENERATED",
  "confidence": 0.87,
  "explanation": "..."
}
```

## 🔑 Setup API Key

```bash
export VOICE_API_KEY="your-secret-key"
```

## 🐳 Docker

```bash
docker build -t voice-api .
docker run -p 8000:8000 -e VOICE_API_KEY="key" voice-api
```

## 🌐 Languages

`ta` `en` `hi` `ml` `te`

## 📚 Full Documentation

See [README.md](README.md)
