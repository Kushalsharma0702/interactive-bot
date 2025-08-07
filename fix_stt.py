#!/usr/bin/env python3
"""
Fixed STT functions with better audio handling
"""

import os
import base64
import tempfile
import subprocess
import requests
from dotenv import load_dotenv

load_dotenv()

def test_fixed_sarvam_stt():
    """Test SARVAM AI with different audio configurations"""
    print("🔧 TESTING FIXED SARVAM AI STT")
    print("="*50)
    
    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        print("❌ No SARVAM API key")
        return False
    
    # Create a simple sine wave test audio (pure tone)
    try:
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_path = temp_file.name
        
        # Generate a simple test audio with ffmpeg
        cmd = [
            'ffmpeg', '-f', 'lavfi', 
            '-i', 'sine=frequency=440:duration=2',  # 440Hz tone for 2 seconds
            '-ar', '16000',  # 16kHz sample rate
            '-ac', '1',      # Mono
            '-acodec', 'pcm_s16le',  # 16-bit PCM
            '-y', temp_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ Failed to create test audio")
            return False
        
        print(f"✅ Created test tone: {os.path.getsize(temp_path)} bytes")
        
        # Test different configurations
        configs = [
            {
                'model': 'saarika:v2.5',
                'language_code': 'en-IN',
                'with_timestamps': 'false'
            },
            {
                'model': 'saarika:v2.5', 
                'language_code': 'unknown',
                'with_timestamps': 'false'
            },
            {
                'model': 'saarika:v1',  # Try older model
                'language_code': 'en-IN',
                'with_timestamps': 'false'
            }
        ]
        
        url = "https://api.sarvam.ai/speech-to-text"
        headers = {"api-subscription-key": api_key}
        
        for i, config in enumerate(configs, 1):
            print(f"\n🧪 Test {i}: {config}")
            
            with open(temp_path, 'rb') as audio_file:
                files = {'file': ('test.wav', audio_file, 'audio/wav')}
                
                response = requests.post(url, headers=headers, files=files, data=config, timeout=30)
                print(f"📥 Status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    transcript = result.get('transcript', '').strip()
                    print(f"📝 Response: {result}")
                    
                    if transcript:
                        print(f"✅ SUCCESS: '{transcript}'")
                        os.unlink(temp_path)
                        return True
                else:
                    print(f"❌ Error: {response.text}")
        
        os.unlink(temp_path)
        print("❌ All SARVAM AI configurations failed")
        return False
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_fixed_gemini_stt():
    """Test Gemini STT with better configuration"""
    print("\n🔧 TESTING FIXED GEMINI STT")
    print("="*50)
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ No Gemini API key")
        return False
    
    try:
        # Create a simple test audio with speech
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_path = temp_file.name
        
        # Try to create speech audio if espeak is available
        try:
            # Simple beep pattern that might be recognized
            cmd = [
                'ffmpeg', '-f', 'lavfi',
                '-i', 'sine=frequency=800:duration=0.5,sine=frequency=400:duration=0.5',
                '-ar', '16000', '-ac', '1', '-acodec', 'pcm_s16le',
                '-y', temp_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print("❌ Failed to create test audio")
                return False
            
            print(f"✅ Created test audio: {os.path.getsize(temp_path)} bytes")
            
        except Exception as e:
            print(f"❌ Audio creation failed: {e}")
            return False
        
        # Convert to base64
        with open(temp_path, 'rb') as f:
            audio_data = f.read()
        
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        
        # Test different Gemini configurations
        models = [
            "gemini-2.5-flash-preview-05-20",
            "gemini-1.5-flash",
            "gemini-1.5-pro"
        ]
        
        for model in models:
            print(f"\n🧪 Testing model: {model}")
            
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            
            # Try different prompts
            prompts = [
                "Listen to this audio and transcribe any speech you hear. If there's no speech, just say 'no speech detected'.",
                "What do you hear in this audio?",
                "Transcribe this audio file."
            ]
            
            for prompt in prompts[:1]:  # Test first prompt only
                payload = {
                    "contents": [
                        {
                            "role": "user",
                            "parts": [
                                {"text": prompt},
                                {
                                    "inlineData": {
                                        "mimeType": "audio/wav",
                                        "data": audio_base64
                                    }
                                }
                            ]
                        }
                    ],
                    "generationConfig": {
                        "temperature": 0.1,
                        "maxOutputTokens": 100
                    }
                }
                
                response = requests.post(url, json=payload, timeout=30)
                print(f"📥 Status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    
                    if 'candidates' in result and len(result['candidates']) > 0:
                        candidate = result['candidates'][0]
                        
                        if 'content' in candidate and 'parts' in candidate['content']:
                            if len(candidate['content']['parts']) > 0:
                                text = candidate['content']['parts'][0].get('text', '')
                                print(f"✅ SUCCESS: '{text}'")
                                os.unlink(temp_path)
                                return True
                            else:
                                print("❌ Empty parts array")
                        else:
                            print(f"❌ Missing content/parts: {candidate}")
                    else:
                        print(f"❌ No candidates: {result}")
                else:
                    print(f"❌ Error: {response.text}")
        
        os.unlink(temp_path)
        print("❌ All Gemini configurations failed")
        return False
        
    except Exception as e:
        print(f"❌ Gemini test failed: {e}")
        return False

def test_simple_text_to_confirm_apis():
    """Test that both APIs work with their primary functions"""
    print("\n🧪 TESTING API CONNECTIVITY")
    print("="*50)
    
    # Test SARVAM TTS
    sarvam_key = os.environ.get("SARVAM_API_KEY")
    if sarvam_key:
        try:
            url = "https://api.sarvam.ai/text-to-speech"
            headers = {
                "api-subscription-key": sarvam_key,
                "Content-Type": "application/json"
            }
            payload = {
                "text": "Testing connectivity",
                "target_language_code": "en-IN",
                "speaker": "anushka",
                "model": "bulbul:v2"
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=15)
            if response.status_code == 200:
                print("✅ SARVAM AI TTS working")
            else:
                print(f"❌ SARVAM AI TTS failed: {response.status_code}")
        except Exception as e:
            print(f"❌ SARVAM AI error: {e}")
    
    # Test Gemini Text Generation
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={gemini_key}"
            payload = {
                "contents": [
                    {"role": "user", "parts": [{"text": "Say hello"}]}
                ]
            }
            
            response = requests.post(url, json=payload, timeout=15)
            if response.status_code == 200:
                print("✅ Gemini text generation working")
            else:
                print(f"❌ Gemini failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Gemini error: {e}")

def main():
    """Main test function"""
    print("🔧 FIXED STT TESTING")
    print("="*60)
    
    # First confirm basic API connectivity
    test_simple_text_to_confirm_apis()
    
    # Then test STT specifically
    sarvam_works = test_fixed_sarvam_stt()
    gemini_works = test_fixed_gemini_stt()
    
    print(f"\n📊 FINAL RESULTS")
    print("="*60)
    print(f"SARVAM AI STT: {'✅ Working' if sarvam_works else '❌ Not working'}")
    print(f"Gemini STT:    {'✅ Working' if gemini_works else '❌ Not working'}")
    
    if not sarvam_works and not gemini_works:
        print("\n🚨 CRITICAL ISSUE: Both STT services failing")
        print("💡 This suggests the problem is likely:")
        print("   1. Audio format incompatibility")
        print("   2. API quota/limits exceeded")
        print("   3. Regional restrictions")
        print("   4. Network/firewall issues")
        
        print("\n🔧 RECOMMENDED FIXES:")
        print("   1. Check API quotas in dashboards")
        print("   2. Try VPN if in restricted region")
        print("   3. Contact API support")
        print("   4. Use alternative STT service temporarily")

if __name__ == "__main__":
    main()
