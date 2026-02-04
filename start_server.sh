#!/bin/bash

# Start the Voice Detection API server

# Load environment variables
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs)
fi

# Check if API key is set
if [ -z "$VOICE_API_KEY" ]; then
    echo "Error: VOICE_API_KEY environment variable is not set"
    echo "Please set it in your .env file or export it"
    exit 1
fi

echo "Starting AI Voice Detection API..."
echo "API Key: $VOICE_API_KEY"
echo "Server will be available at: http://localhost:8000"
echo ""

# Start server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
