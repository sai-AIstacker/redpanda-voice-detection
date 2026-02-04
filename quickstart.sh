#!/bin/bash

# Quick Start Script for AI Voice Detection API

set -e  # Exit on error

echo "========================================="
echo "AI Voice Detection API - Quick Start"
echo "========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check if ffmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "Warning: ffmpeg is not installed"
    echo "Install with: sudo apt-get install ffmpeg (Ubuntu) or brew install ffmpeg (macOS)"
    echo ""
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    # Generate a random API key
    RANDOM_KEY=$(openssl rand -hex 16)
    sed -i "s/your-secret-api-key-here/$RANDOM_KEY/" .env
    echo "✓ .env file created with random API key: $RANDOM_KEY"
    echo ""
else
    echo "✓ .env file already exists"
    echo ""
fi

# Load environment variables
export $(grep -v '^#' .env | xargs)

echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Your API key: $VOICE_API_KEY"
echo ""
echo "To start the server, run:"
echo "  source venv/bin/activate"
echo "  uvicorn app.main:app --host 0.0.0.0 --port 8000"
echo ""
echo "Or simply:"
echo "  ./start_server.sh"
echo ""
echo "To test the API:"
echo "  ./examples.sh"
echo ""
