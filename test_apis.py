#!/usr/bin/env python3
"""
Test script for SARVAM AI Voice Bot
This script helps you test individual components before running the full bot.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_api_keys():
    """Test if API keys are properly set."""
    print("🔑 TESTING API KEYS")
    print("="*40)
    
    gemini_key = os.environ.get("GEMINI_API_KEY", "")
    sarvam_key = os.environ.get("SARVAM_API_KEY", "")
    
    print(f"Gemini API Key: {'✅ Found' if gemini_key and gemini_key != 'your_gemini_api_key_here' else '❌ Missing'}")
    print(f"SARVAM API Key: {'✅ Found' if sarvam_key and sarvam_key != 'your_sarvam_api_key_here' else '❌ Missing'}")
    
    return gemini_key, sarvam_key

def test_gemini_api(api_key):
    """Test Gemini API connectivity."""
    if not api_key or api_key == "your_gemini_api_key_here":
        print("❌ Cannot test Gemini API - API key not set")
        return False
        
    print("\n🤖 TESTING GEMINI API")
    print("="*40)
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"
        payload = {
            "contents": [
                {"role": "user", "parts": [{"text": "Say hello in Hindi"}]}
            ]
        }
        headers = {'Content-Type': 'application/json'}
        
        print("📤 Sending test request to Gemini...")
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            text = result['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ Gemini API working! Response: {text}")
            return True
        else:
            print(f"❌ Gemini API error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini API test failed: {e}")
        return False

def test_sarvam_api(api_key):
    """Test SARVAM AI API connectivity."""
    if not api_key or api_key == "your_sarvam_api_key_here":
        print("❌ Cannot test SARVAM API - API key not set")
        return False
        
    print("\n🇮🇳 TESTING SARVAM AI API")
    print("="*40)
    
    try:
        # Test TTS endpoint
        url = "https://api.sarvam.ai/text-to-speech"
        headers = {
            "api-subscription-key": api_key,
            "Content-Type": "application/json"
        }
        payload = {
            "text": "नमस्ते",  # Hello in Hindi
            "target_language_code": "hi-IN",
            "speaker": "Anushka",
            "model": "bulbul:v2"
        }
        
        print("📤 Sending test TTS request to SARVAM AI...")
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if 'audios' in result and result['audios']:
                print("✅ SARVAM AI TTS working!")
                return True
            else:
                print("❌ SARVAM AI TTS response missing audio data")
                return False
        else:
            print(f"❌ SARVAM AI error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ SARVAM AI test failed: {e}")
        return False

def main():
    """Main test function."""
    print("🧪 VOICE BOT API TESTING")
    print("="*50)
    
    # Test API keys
    gemini_key, sarvam_key = test_api_keys()
    
    # Test APIs
    gemini_ok = test_gemini_api(gemini_key)
    sarvam_ok = test_sarvam_api(sarvam_key)
    
    print("\n📊 TEST RESULTS")
    print("="*40)
    print(f"Gemini API: {'✅ Working' if gemini_ok else '❌ Failed'}")
    print(f"SARVAM AI: {'✅ Working' if sarvam_ok else '❌ Failed'}")
    
    if gemini_ok or sarvam_ok:
        print("\n🎉 At least one API is working!")
        print("You can start the voice bot with: python app.py")
        
        if not sarvam_ok:
            print("⚠️  Note: SARVAM AI not working, will use Gemini fallback")
    else:
        print("\n❌ No APIs are working. Please check your API keys.")
        print("\n🔧 To fix:")
        print("1. Get Gemini API key: https://aistudio.google.com/app/apikey")
        print("2. Get SARVAM AI key: https://dashboard.sarvam.ai/")
        print("3. Update your .env file with the keys")

if __name__ == "__main__":
    main()
