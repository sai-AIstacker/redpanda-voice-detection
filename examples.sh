#!/bin/bash

# Example curl requests for AI Voice Detection API

# Set your API key
API_KEY="your-secret-api-key-here"
BASE_URL="http://localhost:8000"

echo "========================================="
echo "AI Voice Detection API - Example Requests"
echo "========================================="
echo ""

# 1. Health Check
echo "1. Health Check"
echo "---"
curl -s ${BASE_URL}/health | jq '.'
echo ""
echo ""

# 2. Voice Detection with URL (English)
echo "2. Voice Detection - Audio URL (English)"
echo "---"
curl -s -X POST ${BASE_URL}/api/v1/voice-detection \
  -H "Authorization: Bearer ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "language": "en",
    "message": "Test sample from public URL"
  }' | jq '.'
echo ""
echo ""

# 3. Voice Detection with URL (Tamil)
echo "3. Voice Detection - Audio URL (Tamil)"
echo "---"
curl -s -X POST ${BASE_URL}/api/v1/voice-detection \
  -H "Authorization: Bearer ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "language": "ta"
  }' | jq '.'
echo ""
echo ""

# 4. Voice Detection with Base64 (if sample.mp3 exists)
if [ -f "sample.mp3" ]; then
  echo "4. Voice Detection - Base64 Encoded Audio"
  echo "---"
  BASE64_AUDIO=$(base64 -w 0 sample.mp3)
  curl -s -X POST ${BASE_URL}/api/v1/voice-detection \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -d "{\"audio_base64\": \"${BASE64_AUDIO}\", \"language\": \"en\"}" | jq '.'
  echo ""
  echo ""
fi

# 5. Error Test - Missing API Key
echo "5. Error Test - Missing API Key (401)"
echo "---"
curl -s -X POST ${BASE_URL}/api/v1/voice-detection \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "language": "en"
  }' | jq '.'
echo ""
echo ""

# 6. Error Test - Invalid API Key
echo "6. Error Test - Invalid API Key (401)"
echo "---"
curl -s -X POST ${BASE_URL}/api/v1/voice-detection \
  -H "Authorization: Bearer invalid-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "language": "en"
  }' | jq '.'
echo ""
echo ""

# 7. Error Test - Missing Audio Input
echo "7. Error Test - Missing Audio Input (400)"
echo "---"
curl -s -X POST ${BASE_URL}/api/v1/voice-detection \
  -H "Authorization: Bearer ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "language": "en"
  }' | jq '.'
echo ""
echo ""

# 8. Error Test - Invalid Language
echo "8. Error Test - Invalid Language (400)"
echo "---"
curl -s -X POST ${BASE_URL}/api/v1/voice-detection \
  -H "Authorization: Bearer ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "language": "fr"
  }' | jq '.'
echo ""
echo ""

echo "========================================="
echo "Examples Complete"
echo "========================================="
