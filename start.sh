#!/bin/bash

# Start script for SARVAM AI Voice Bot

echo "🎤 Starting SARVAM AI Voice Bot..."
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "Please create a .env file with your API keys:"
    echo "GEMINI_API_KEY=\"your_gemini_api_key_here\""
    echo "SARVAM_API_KEY=\"your_sarvam_api_key_here\""
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed"
    exit 1
fi

echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "🧪 Testing setup..."
python3 test_setup.py

if [ $? -eq 0 ]; then
    echo ""
    echo "🚀 Starting the voice bot..."
    echo "🌐 Open http://localhost:5000 in your browser"
    echo ""
    python3 app.py
else
    echo ""
    echo "❌ Setup test failed. Please fix the issues and try again."
    exit 1
fi
