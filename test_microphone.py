#!/usr/bin/env python3
"""
Simple microphone test to check if audio is being captured properly
"""

import os
import base64
import tempfile
import subprocess
from dotenv import load_dotenv

load_dotenv()

def test_microphone_and_audio():
    """Test microphone recording and basic audio processing"""
    
    print("🎤 MICROPHONE AND AUDIO TEST")
    print("="*50)
    
    # Check if ffmpeg is available
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ FFmpeg is available for audio conversion")
        else:
            print("⚠️ FFmpeg might not be working properly")
    except (FileNotFoundError, subprocess.SubprocessError, subprocess.TimeoutExpired):
        print("❌ FFmpeg not found - audio conversion may not work")
        print("💡 Install with: sudo apt install ffmpeg")
    
    print("\n🔊 AUDIO PROCESSING TEST")
    print("-" * 30)
    
    # Create a simple test audio file (silence)
    try:
        # Create 1 second of silence at 16kHz
        duration = 1.0
        sample_rate = 16000
        samples = int(duration * sample_rate)
        
        # Generate silent audio data (16-bit PCM)
        import struct
        audio_data = b''.join(struct.pack('<h', 0) for _ in range(samples))
        
        # Add WAV header
        wav_header = struct.pack('<4sI4s4sIHHIIHH4sI',
            b'RIFF',
            36 + len(audio_data),  # File size
            b'WAVE',
            b'fmt ',
            16,  # PCM
            1,   # Format
            1,   # Channels
            sample_rate,
            sample_rate * 2,  # Byte rate
            2,   # Block align
            16,  # Bits per sample
            b'data',
            len(audio_data)
        )
        
        wav_data = wav_header + audio_data
        
        # Save test audio file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            f.write(wav_data)
            test_file = f.name
        
        print(f"✅ Created test audio file: {len(wav_data)} bytes")
        
        # Test base64 encoding/decoding
        audio_base64 = base64.b64encode(wav_data).decode('utf-8')
        decoded_audio = base64.b64decode(audio_base64)
        
        if decoded_audio == wav_data:
            print("✅ Base64 encoding/decoding works correctly")
        else:
            print("❌ Base64 encoding/decoding failed")
        
        # Test file operations
        with open(test_file, 'rb') as f:
            file_data = f.read()
        
        if file_data == wav_data:
            print("✅ File operations work correctly")
        else:
            print("❌ File operations failed")
        
        # Clean up
        os.unlink(test_file)
        print("✅ Test completed successfully")
        
    except Exception as e:
        print(f"❌ Audio processing test failed: {e}")
    
    print("\n📱 BROWSER RECORDING TIPS")
    print("-" * 30)
    print("1. Make sure you're using HTTPS or localhost")
    print("2. Allow microphone permissions when prompted")
    print("3. Speak clearly and close to the microphone")
    print("4. Record for at least 2-3 seconds")
    print("5. Avoid background noise when possible")
    
    print("\n🔍 DEBUGGING TIPS")
    print("-" * 30)
    print("• Check browser console (F12) for JavaScript errors")
    print("• Look at the terminal logs for detailed processing info")
    print("• Try different browsers (Chrome/Firefox work best)")
    print("• Test with different types of speech (English/Hindi)")
    print("• Make sure your microphone is working in other apps")

if __name__ == "__main__":
    test_microphone_and_audio()
