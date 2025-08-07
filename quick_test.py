#!/usr/bin/env python3
"""
Quick test for API functionality
"""

import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()

def test_sarvam_with_simple_audio():
    """Test SARVAM AI with a simple text-to-speech first to ensure the API key works."""
    print("🧪 TESTING SARVAM AI TTS (to verify API key)...")
    
    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        print("❌ No SARVAM API key found")
        return False
    
    try:
        url = "https://api.sarvam.ai/text-to-speech"
        headers = {
            "api-subscription-key": api_key,
            "Content-Type": "application/json"
        }
        payload = {
            "text": "Hello, this is a test",
            "target_language_code": "en-IN",
            "speaker": "anushka",
            "model": "bulbul:v2"
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'audios' in result:
                print("✅ SARVAM AI TTS working - API key is valid!")
                return True
        else:
            print(f"❌ TTS Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ TTS Test failed: {e}")
        return False

def test_gemini_simple():
    """Test Gemini API with simple text generation."""
    print("\n🧪 TESTING GEMINI API...")
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ No Gemini API key found")
        return False
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"
        payload = {
            "contents": [
                {"role": "user", "parts": [{"text": "Say 'Hello World' in Hindi"}]}
            ]
        }
        
        response = requests.post(url, json=payload, timeout=30)
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result and len(result['candidates']) > 0:
                candidate = result['candidates'][0]
                if 'content' in candidate and 'parts' in candidate['content']:
                    text = candidate['content']['parts'][0]['text']
                    print(f"✅ Gemini working! Response: {text}")
                    return True
        else:
            print(f"❌ Gemini Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini Test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 QUICK API TESTS")
    print("="*40)
    
    sarvam_ok = test_sarvam_with_simple_audio()
    gemini_ok = test_gemini_simple()
    
    print(f"\n📊 RESULTS:")
    print(f"SARVAM AI: {'✅ Working' if sarvam_ok else '❌ Failed'}")
    print(f"Gemini: {'✅ Working' if gemini_ok else '❌ Failed'}")
    
    if sarvam_ok and gemini_ok:
        print("\n🎉 Both APIs working! You can now test the voice bot.")
        print("💡 The audio format issue might be resolved with the fixes.")
    elif gemini_ok:
        print("\n⚠️ Only Gemini working - voice bot will use Gemini for everything.")
    else:
        print("\n❌ Neither API working properly.")
