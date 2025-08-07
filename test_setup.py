#!/usr/bin/env python3
"""
Test script for SARVAM AI Voice Bot
Run this to test your API keys and basic functionality.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_gemini_api():
    """Test Gemini API connection."""
    print("🔍 Testing Gemini API...")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or "your_gemini_api_key_here" in api_key:
        print("❌ Gemini API key not set properly")
        return False
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"
        payload = {
            "contents": [
                {"role": "user", "parts": [{"text": "Hello, respond with just 'Hello World'"}]}
            ]
        }
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            print("✅ Gemini API working")
            return True
        else:
            print(f"❌ Gemini API error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini API error: {e}")
        return False

def test_sarvam_api():
    """Test SARVAM AI API connection."""
    print("🔍 Testing SARVAM AI API...")
    
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key or "your_sarvam_api_key_here" in api_key:
        print("❌ SARVAM AI API key not set properly")
        return False
    
    try:
        # Test with a simple TTS request
        url = "https://api.sarvam.ai/text-to-speech"
        headers = {
            "api-subscription-key": api_key,
            "Content-Type": "application/json"
        }
        payload = {
            "text": "Hello",
            "target_language_code": "en-IN",
            "speaker": "Anushka",
            "model": "bulbul:v2"
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            print("✅ SARVAM AI API working")
            return True
        else:
            print(f"❌ SARVAM AI API error: {response.status_code}")
            if response.status_code == 403:
                print("   This might be due to API key issues or account limits")
            return False
            
    except Exception as e:
        print(f"❌ SARVAM AI API error: {e}")
        return False

def check_dependencies():
    """Check if required dependencies are installed."""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'flask',
        'flask_socketio', 
        'requests',
        'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("   Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies installed")
        return True

def main():
    """Main test function."""
    print("🧪 Testing SARVAM AI Voice Bot Setup\n")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("   Create a .env file with your API keys")
        sys.exit(1)
    
    print("✅ .env file found\n")
    
    # Run tests
    tests = [
        check_dependencies,
        test_gemini_api,
        test_sarvam_api
    ]
    
    results = []
    for test in tests:
        result = test()
        results.append(result)
        print()
    
    # Summary
    if all(results):
        print("🎉 All tests passed! Your voice bot is ready to run.")
        print("\n🚀 Start the bot with: python app.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
