#!/usr/bin/env python3
"""
Advanced Audio Quality Test - Test the actual recorded audio
"""
import os
import tempfile
import subprocess
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

def play_recorded_audio(audio_file_path):
    """Play the recorded audio to verify quality"""
    print("🔊 TESTING AUDIO PLAYBACK")
    print("="*50)
    
    try:
        # Try to play the audio file
        print(f"📁 Audio file: {audio_file_path}")
        print(f"📊 File size: {os.path.getsize(audio_file_path)} bytes")
        
        # Use paplay (PulseAudio) to play audio
        print("🎵 Playing recorded audio...")
        result = subprocess.run(['paplay', audio_file_path], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ Audio playback successful!")
            print("🎧 Did you hear the audio clearly? (This confirms microphone quality)")
            return True
        else:
            print(f"❌ Playback failed: {result.stderr}")
            
    except FileNotFoundError:
        print("❌ paplay not found, trying aplay...")
        try:
            result = subprocess.run(['aplay', audio_file_path], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print("✅ Audio playback successful with aplay!")
                return True
        except FileNotFoundError:
            print("❌ No audio players found")
    except Exception as e:
        print(f"❌ Playback error: {e}")
    
    return False

def convert_to_different_formats(audio_file_path):
    """Convert audio to different formats for testing"""
    print("\n🔄 TESTING DIFFERENT AUDIO FORMATS")
    print("="*50)
    
    formats_to_test = [
        {'ext': 'wav', 'params': ['-acodec', 'pcm_s16le', '-ar', '16000', '-ac', '1']},
        {'ext': 'wav', 'params': ['-acodec', 'pcm_s16le', '-ar', '22050', '-ac', '1']},
        {'ext': 'wav', 'params': ['-acodec', 'pcm_s16le', '-ar', '44100', '-ac', '1']},
        {'ext': 'flac', 'params': ['-acodec', 'flac', '-ar', '16000', '-ac', '1']}
    ]
    
    converted_files = []
    
    for i, fmt in enumerate(formats_to_test):
        try:
            with tempfile.NamedTemporaryFile(suffix=f'.{fmt["ext"]}', delete=False) as temp_file:
                output_path = temp_file.name
            
            cmd = ['ffmpeg', '-i', audio_file_path] + fmt['params'] + ['-y', output_path]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                file_size = os.path.getsize(output_path)
                sample_rate = fmt['params'][fmt['params'].index('-ar') + 1]
                print(f"✅ Format {i+1}: {fmt['ext']} at {sample_rate}Hz - {file_size} bytes")
                converted_files.append({'path': output_path, 'format': fmt['ext'], 'sample_rate': sample_rate})
            else:
                print(f"❌ Format {i+1} conversion failed: {result.stderr}")
                
        except Exception as e:
            print(f"❌ Format {i+1} error: {e}")
    
    return converted_files

def test_gemini_with_different_formats(converted_files):
    """Test Gemini STT with different audio formats"""
    print("\n🤖 TESTING GEMINI WITH DIFFERENT FORMATS")
    print("="*50)
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ No Gemini API key")
        return False
    
    for i, file_info in enumerate(converted_files):
        print(f"\n📊 Testing format {i+1}: {file_info['format']} at {file_info['sample_rate']}Hz")
        
        try:
            # Read and encode audio
            with open(file_info['path'], 'rb') as f:
                audio_data = f.read()
            
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            # Determine MIME type
            mime_type = f"audio/{file_info['format']}"
            if file_info['format'] == 'wav':
                mime_type = "audio/wav"
            elif file_info['format'] == 'flac':
                mime_type = "audio/flac"
            
            # Enhanced prompt for Gemini
            prompt = f"""Please transcribe the speech from this audio file. The audio is in {file_info['format']} format at {file_info['sample_rate']}Hz sample rate.

Guidelines:
1. Listen carefully for any speech content
2. If you hear clear speech, transcribe it exactly
3. If speech is unclear, respond with "UNCLEAR_SPEECH"
4. If no speech is detected, respond with "NO_SPEECH_DETECTED"
5. Do not add any explanations, just the transcription or status"""

            payload = {
                "contents": [{
                    "role": "user",
                    "parts": [
                        {"text": prompt},
                        {
                            "inlineData": {
                                "mimeType": mime_type,
                                "data": audio_base64
                            }
                        }
                    ]
                }],
                "generationConfig": {
                    "temperature": 0.1,
                    "maxOutputTokens": 100
                }
            }
            
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"
            
            print(f"📤 Sending {len(audio_base64)} characters to Gemini...")
            response = requests.post(url, json=payload, timeout=60)
            
            print(f"📥 Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                
                if 'candidates' in result and len(result['candidates']) > 0:
                    candidate = result['candidates'][0]
                    
                    if 'content' in candidate and 'parts' in candidate['content']:
                        parts = candidate['content']['parts']
                        if parts and len(parts) > 0 and 'text' in parts[0]:
                            transcription = parts[0]['text'].strip()
                            print(f"✅ SUCCESS! Transcription: '{transcription}'")
                            
                            if transcription not in ["UNCLEAR_SPEECH", "NO_SPEECH_DETECTED"]:
                                print(f"🎉 BREAKTHROUGH! Format {file_info['format']} at {file_info['sample_rate']}Hz works!")
                                return True
                        else:
                            print("❌ No text in response parts")
                    else:
                        print(f"❌ Missing content/parts. Finish reason: {candidate.get('finishReason', 'unknown')}")
                else:
                    print("❌ No candidates in response")
            else:
                print(f"❌ API Error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Error testing format {i+1}: {e}")
        
        # Clean up
        try:
            os.unlink(file_info['path'])
        except:
            pass
    
    return False

def main():
    """Main test function"""
    print("🎯 ADVANCED AUDIO QUALITY TEST")
    print("="*60)
    
    # First, record a new high-quality audio sample
    print("🎤 Recording new high-quality audio sample...")
    print("🗣️ In 3 seconds, say LOUDLY and CLEARLY:")
    print("   'HELLO THIS IS A COMPREHENSIVE TEST OF VOICE RECOGNITION'")
    
    import time
    time.sleep(3)
    
    # Record with high quality settings
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
        temp_path = temp_file.name
    
    try:
        cmd = [
            'arecord', 
            '-d', '5',        # 5 seconds
            '-f', 'cd',       # CD quality
            '-t', 'wav',      # WAV format
            '-c', '1',        # Mono
            '-r', '44100',    # High sample rate
            temp_path
        ]
        
        print("🎙️ Recording NOW! Speak clearly...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0:
            file_size = os.path.getsize(temp_path)
            print(f"✅ Recording successful: {file_size} bytes")
            
            # Test audio playback
            play_successful = play_recorded_audio(temp_path)
            
            if play_successful:
                print("\n🔄 Converting to different formats for STT testing...")
                converted_files = convert_to_different_formats(temp_path)
                
                if converted_files:
                    success = test_gemini_with_different_formats(converted_files)
                    
                    if success:
                        print("\n🎉 SUCCESS! Found working audio format!")
                        print("💡 The voice bot should work with better audio settings.")
                    else:
                        print("\n❌ All formats failed STT")
                        print("💡 This suggests the speech content might need to be clearer/louder")
                else:
                    print("❌ No audio formats could be created")
            else:
                print("⚠️ Could not verify audio playback")
                
        else:
            print(f"❌ Recording failed: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Recording error: {e}")
    
    finally:
        # Clean up
        try:
            os.unlink(temp_path)
        except:
            pass
    
    print("\n" + "="*60)
    print("🎯 CONCLUSION:")
    print("If audio playback worked but STT failed, the issue is:")
    print("1. Speech needs to be MUCH louder and clearer")
    print("2. Use shorter, simpler phrases")
    print("3. Speak directly into microphone (2-3 inches away)")
    print("4. Ensure completely quiet environment")

if __name__ == "__main__":
    main()
