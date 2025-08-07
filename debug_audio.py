#!/usr/bin/env python3
"""
Comprehensive audio debugging script to test STT functionality
"""

import os
import sys
import base64
import tempfile
import subprocess
import requests
from dotenv import load_dotenv

load_dotenv()

def test_system_microphone():
    """Test if system microphone is working"""
    print("🎤 TESTING SYSTEM MICROPHONE")
    print("="*50)
    
    try:
        # Try to record 3 seconds of audio using system tools
        print("📹 Recording 3 seconds of test audio...")
        print("🗣️ SAY: 'Hello, this is a microphone test'")
        
        # Create temporary file for recording
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_path = temp_file.name
        
        # Use arecord (Linux) to record audio
        try:
            cmd = [
                'arecord', 
                '-d', '3',  # 3 seconds
                '-f', 'cd',  # CD quality
                '-t', 'wav',  # WAV format
                temp_path
            ]
            
            print("🎙️ Recording in 3 seconds... Get ready to speak!")
            import time
            time.sleep(3)
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                # Check file size
                file_size = os.path.getsize(temp_path)
                print(f"✅ Recording successful: {file_size} bytes")
                
                if file_size > 1000:
                    print("✅ Audio file has good size")
                    return temp_path
                else:
                    print("⚠️ Audio file is very small - might be silent")
                    
            else:
                print(f"❌ Recording failed: {result.stderr}")
                
        except FileNotFoundError:
            print("❌ arecord not found. Trying with ffmpeg...")
            
            # Try with ffmpeg
            try:
                cmd = [
                    'ffmpeg', 
                    '-f', 'pulse',  # PulseAudio input
                    '-i', 'default',  # Default input device
                    '-t', '3',  # 3 seconds
                    '-acodec', 'pcm_s16le',
                    '-ar', '16000',
                    '-ac', '1',
                    '-y',
                    temp_path
                ]
                
                print("🎙️ Recording with ffmpeg in 3 seconds...")
                time.sleep(3)
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    file_size = os.path.getsize(temp_path)
                    print(f"✅ FFmpeg recording successful: {file_size} bytes")
                    return temp_path
                else:
                    print(f"❌ FFmpeg recording failed: {result.stderr}")
                    
            except FileNotFoundError:
                print("❌ Neither arecord nor ffmpeg available")
                
    except Exception as e:
        print(f"❌ System microphone test failed: {e}")
    
    return None

def test_sarvam_stt_with_file(audio_file_path):
    """Test SARVAM AI STT with a real audio file"""
    print("\n🧪 TESTING SARVAM AI STT WITH REAL AUDIO")
    print("="*50)
    
    api_key = os.environ.get("SARVAM_API_KEY")
    if not api_key:
        print("❌ No SARVAM API key found")
        return False
    
    try:
        url = "https://api.sarvam.ai/speech-to-text"
        headers = {
            "api-subscription-key": api_key
        }
        
        print(f"📁 Testing with file: {audio_file_path}")
        print(f"📊 File size: {os.path.getsize(audio_file_path)} bytes")
        
        with open(audio_file_path, 'rb') as audio_file:
            files = {
                'file': ('test_audio.wav', audio_file, 'audio/wav')
            }
            data = {
                'model': 'saarika:v2.5',
                'language_code': 'en-IN',  # Force English first
                'with_timestamps': 'false'
            }
            
            print("📤 Sending to SARVAM AI...")
            response = requests.post(url, headers=headers, files=files, data=data, timeout=30)
            print(f"📥 Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"📊 Full response: {result}")
                
                transcript = result.get('transcript', '').strip()
                language = result.get('language_code', 'unknown')
                
                if transcript:
                    print(f"✅ SARVAM AI STT SUCCESS!")
                    print(f"📝 Transcript: '{transcript}'")
                    print(f"🌍 Language: {language}")
                    return True
                else:
                    print("⚠️ SARVAM AI returned empty transcript")
                    print("🔍 Possible reasons:")
                    print("   • Audio too quiet or unclear")
                    print("   • Background noise")
                    print("   • Unsupported audio format")
                    print("   • Speech too fast/slow")
                    return False
            else:
                print(f"❌ SARVAM AI API error: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ SARVAM AI test failed: {e}")
        return False

def test_gemini_stt_with_file(audio_file_path):
    """Test Gemini STT with a real audio file"""
    print("\n🧪 TESTING GEMINI STT WITH REAL AUDIO")
    print("="*50)
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ No Gemini API key found")
        return False
    
    try:
        # Convert audio to base64
        with open(audio_file_path, 'rb') as f:
            audio_data = f.read()
        
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        print(f"📊 Base64 audio size: {len(audio_base64)} characters")
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"
        
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": "Transcribe this audio exactly. Respond with only the spoken text, nothing else."},
                        {
                            "inlineData": {
                                "mimeType": "audio/wav",
                                "data": audio_base64
                            }
                        }
                    ]
                }
            ]
        }
        
        print("📤 Sending to Gemini...")
        headers = {'Content-Type': 'application/json'}
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"📊 Response structure: {list(result.keys())}")
            
            if 'candidates' in result and len(result['candidates']) > 0:
                candidate = result['candidates'][0]
                if 'content' in candidate and 'parts' in candidate['content']:
                    transcript = candidate['content']['parts'][0]['text']
                    print(f"✅ GEMINI STT SUCCESS!")
                    print(f"📝 Transcript: '{transcript}'")
                    return True
                else:
                    print("❌ Gemini response missing content/parts")
                    print(f"📊 Candidate structure: {candidate}")
            else:
                print("❌ Gemini response missing candidates")
                print(f"📊 Full response: {result}")
            return False
        else:
            print(f"❌ Gemini API error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini STT test failed: {e}")
        return False

def create_test_audio():
    """Create a simple test audio file using text-to-speech"""
    print("\n🔊 CREATING TEST AUDIO WITH TTS")
    print("="*50)
    
    # Try to create test audio using system TTS
    test_text = "Hello, this is a test of the speech recognition system."
    
    try:
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_path = temp_file.name
        
        # Try espeak (Linux TTS)
        try:
            cmd = [
                'espeak', 
                '-w', temp_path,  # Write to file
                '-s', '150',      # Speed
                '-a', '100',      # Amplitude
                test_text
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
                print(f"✅ Created test audio with espeak: {os.path.getsize(temp_path)} bytes")
                print(f"📝 Text: '{test_text}'")
                return temp_path
            else:
                print("⚠️ espeak failed or produced empty file")
                
        except FileNotFoundError:
            print("❌ espeak not available")
    
    except Exception as e:
        print(f"❌ Test audio creation failed: {e}")
    
    return None

def main():
    """Main debugging function"""
    print("🔍 COMPREHENSIVE AUDIO DEBUGGING")
    print("="*60)
    
    # Test 1: Create synthetic test audio
    print("\n1️⃣ TESTING WITH SYNTHETIC AUDIO")
    test_audio_path = create_test_audio()
    
    if test_audio_path:
        sarvam_synthetic = test_sarvam_stt_with_file(test_audio_path)
        gemini_synthetic = test_gemini_stt_with_file(test_audio_path)
        os.unlink(test_audio_path)  # Clean up
    else:
        print("⚠️ Skipping synthetic audio tests - no TTS available")
        sarvam_synthetic = False
        gemini_synthetic = False
    
    # Test 2: Record real audio
    print("\n2️⃣ TESTING WITH REAL MICROPHONE")
    real_audio_path = test_system_microphone()
    
    if real_audio_path:
        sarvam_real = test_sarvam_stt_with_file(real_audio_path)
        gemini_real = test_gemini_stt_with_file(real_audio_path)
        
        # Keep the file for manual inspection
        print(f"💾 Real audio saved at: {real_audio_path}")
        print("   You can play this file to check audio quality")
    else:
        print("⚠️ Skipping real audio tests - no recording available")
        sarvam_real = False
        gemini_real = False
    
    # Results summary
    print("\n📊 DEBUGGING RESULTS")
    print("="*60)
    print(f"SARVAM AI STT (Synthetic): {'✅ Working' if sarvam_synthetic else '❌ Failed'}")
    print(f"SARVAM AI STT (Real):      {'✅ Working' if sarvam_real else '❌ Failed'}")
    print(f"Gemini STT (Synthetic):    {'✅ Working' if gemini_synthetic else '❌ Failed'}")
    print(f"Gemini STT (Real):         {'✅ Working' if gemini_real else '❌ Failed'}")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS")
    print("="*60)
    
    if not any([sarvam_synthetic, sarvam_real, gemini_synthetic, gemini_real]):
        print("❌ ALL STT TESTS FAILED")
        print("🔧 Possible solutions:")
        print("   1. Check API keys are valid")
        print("   2. Test microphone in other applications")
        print("   3. Check internet connection")
        print("   4. Try different audio input device")
        
    elif sarvam_synthetic or gemini_synthetic:
        print("✅ STT works with synthetic audio")
        if not (sarvam_real or gemini_real):
            print("❌ STT fails with real microphone")
            print("🔧 Audio input problem - check:")
            print("   1. Microphone permissions")
            print("   2. Microphone volume/sensitivity")
            print("   3. Background noise")
            print("   4. Speak louder and clearer")
    
    print("\n🎤 NEXT STEPS FOR VOICE BOT:")
    print("="*60)
    
    if sarvam_real or gemini_real:
        print("✅ Your system can handle voice input!")
        print("🚀 Try the voice bot again with:")
        print("   • Speak louder and clearer")
        print("   • Get closer to microphone (2-3 inches)")
        print("   • Use complete sentences")
        print("   • Minimize background noise")
    else:
        print("⚠️ Voice input needs improvement")
        print("🔧 Before using voice bot:")
        print("   1. Test microphone in system settings")
        print("   2. Adjust microphone volume to 80%+")
        print("   3. Use external microphone if possible")
        print("   4. Find quiet environment")

if __name__ == "__main__":
    main()
