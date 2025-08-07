# app.py
# This is the backend for the voice bot, handling all API calls and logic.
# Requires: Flask, Flask-SocketIO, python-engineio, python-socketio, requests
# To install dependencies: pip install Flask Flask-SocketIO python-engineio python-socketio requests gevent waitress

# IMPORTANT: Monkey-patching must happen at the very top of the script
from gevent import monkey
monkey.patch_all()

import base64
import os
import requests
import io
import wave
import tempfile
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION ---
# Note: Storing API keys directly in code is a security risk.
# For production, use environment variables.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyAqZda3fcOkOZ6PrjItS3OxiFC78L_e92o")  # Replace with your own key
SARVAM_API_KEY = os.environ.get("SARVAM_API_KEY", "sk_1mmdxfpo_sLrj6LUv1gv07sIlpJnqLB39")  # Replace with your SARVAM AI key

# --- FLASK AND SOCKET.IO SETUP ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key'
# Use async_mode='gevent' for compatibility
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='gevent')

@app.route('/')
def index():
    """Serves the main HTML page for the voice bot."""
    return render_template('index.html')

# --- API HELPER FUNCTIONS ---

def call_sarvam_stt(audio_file_path):
    """
    Transcribes audio to text using SARVAM AI Speech-to-Text API.
    Supports multiple Indian languages and auto-detects language.
    """
    print("🔍 SARVAM AI STT: Starting transcription process...")
    print(f"📁 Audio file: {audio_file_path}")
    
    if SARVAM_API_KEY == "your_sarvam_api_key_here":
        print("⚠️  WARNING: SARVAM API key not set - using placeholder")
        return None, None
    
    try:
        url = "https://api.sarvam.ai/speech-to-text"
        headers = {
            "api-subscription-key": SARVAM_API_KEY
        }
        print(f"🌐 Making request to: {url}")
        print(f"📁 File size: {os.path.getsize(audio_file_path)} bytes")
        
        # Check if file exists and has content
        if not os.path.exists(audio_file_path) or os.path.getsize(audio_file_path) == 0:
            print("❌ Audio file is empty or doesn't exist")
            return None, None
        
        with open(audio_file_path, 'rb') as audio_file:
            # Determine file format and MIME type
            file_ext = os.path.splitext(audio_file_path)[1].lower()
            if file_ext == '.webm':
                mime_type = 'audio/webm'
                file_name = 'audio.webm'
            elif file_ext == '.wav':
                mime_type = 'audio/wav'
                file_name = 'audio.wav'
            elif file_ext == '.mp3':
                mime_type = 'audio/mpeg'
                file_name = 'audio.mp3'
            else:
                # Default to WebM since that's what the browser sends
                mime_type = 'audio/webm'
                file_name = 'audio.webm'
            
            print(f"🎵 Using MIME type: {mime_type}")
            
            files = {
                'file': (file_name, audio_file, mime_type)
            }
            data = {
                'model': 'saarika:v2.5',  # Latest model
                'language_code': 'unknown',  # Auto-detect language
                'with_timestamps': 'false'
            }
            print("📤 Sending audio file to SARVAM AI...")
            print(f"📋 Request data: {data}")
            
            response = requests.post(url, headers=headers, files=files, data=data, timeout=60)
            print(f"📥 Response status: {response.status_code}")
            
            if response.status_code != 200:
                print(f"❌ API Error: {response.status_code} - {response.text}")
                return None, None
                
            response.raise_for_status()
            
            result = response.json()
            print(f"📊 Full API response: {result}")
            
            transcript = result.get('transcript', '').strip()
            detected_language = result.get('language_code', 'en-IN')
            
            # Check if transcript is meaningful
            if not transcript:
                print("⚠️ SARVAM AI returned empty transcript")
                print("🔍 This could be due to unclear audio, background noise, or unsupported content")
                # Return None to trigger fallback, but keep the detected language
                return None, detected_language
            
            print(f"✅ SARVAM STT SUCCESS!")
            print(f"📝 Transcript: '{transcript}'")
            print(f"🌍 Language: {detected_language}")
            return transcript, detected_language
            
    except requests.exceptions.RequestException as e:
        print(f"💥 SARVAM AI STT API ERROR: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"📄 Response content: {e.response.text}")
        return None, None
    except Exception as e:
        print(f"💥 Unexpected error in SARVAM STT: {e}")
        return None, None

def call_sarvam_tts(text, language_code, speaker="anushka"):
    """
    Converts text to speech using SARVAM AI Text-to-Speech API.
    Supports multiple Indian languages with native voices.
    """
    print(f"🔊 SARVAM AI TTS: Starting speech synthesis...")
    print(f"📝 Text: '{text}'")
    print(f"🌍 Language: {language_code}")
    print(f"🎭 Speaker: {speaker}")
    
    if SARVAM_API_KEY == "your_sarvam_api_key_here":
        print("⚠️  WARNING: SARVAM API key not set - using placeholder")
        return None
    
    try:
        url = "https://api.sarvam.ai/text-to-speech"
        headers = {
            "api-subscription-key": SARVAM_API_KEY,
            "Content-Type": "application/json"
        }
        print(f"🌐 Making request to: {url}")
        
        payload = {
            "text": text,
            "target_language_code": language_code,
            "speaker": speaker,
            "pitch": 0.0,
            "pace": 1.0,
            "loudness": 1.0,
            "speech_sample_rate": 22050,
            "enable_preprocessing": True,
            "model": "bulbul:v2",
            "output_audio_codec": "wav"
        }
        print(f"📤 Payload: {payload}")
        
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ API Error: {response.status_code} - {response.text}")
            return None
            
        response.raise_for_status()
        
        result = response.json()
        print(f"📊 API response keys: {list(result.keys())}")
        
        if 'audios' not in result or not result['audios']:
            print("❌ No audio data in response")
            return None
            
        audio_base64 = result['audios'][0]  # Get first audio file
        audio_data = base64.b64decode(audio_base64)
        
        print(f"✅ SARVAM TTS SUCCESS!")
        print(f"🎵 Audio size: {len(audio_data)} bytes")
        return audio_data
        
    except requests.exceptions.RequestException as e:
        print(f"💥 SARVAM AI TTS API ERROR: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"📄 Response content: {e.response.text}")
        return None
    except Exception as e:
        print(f"💥 Unexpected error in SARVAM TTS: {e}")
        return None

def detect_language_and_get_voice(language_code):
    """
    Maps detected language codes to appropriate SARVAM AI voices.
    Updated with correct SARVAM AI voice names.
    """
    voice_mapping = {
        'hi-IN': 'anushka',    # Hindi - Female
        'bn-IN': 'vidya',      # Bengali - Female  
        'gu-IN': 'manisha',    # Gujarati - Female
        'ml-IN': 'arya',       # Malayalam - Female
        'mr-IN': 'anushka',    # Marathi - Female
        'ne-IN': 'anushka',    # Nepali - Female
        'pa-IN': 'anushka',    # Punjabi - Female
        'ta-IN': 'arya',       # Tamil - Female
        'te-IN': 'vidya',      # Telugu - Female
        'ur-IN': 'anushka',    # Urdu - Female
        'en-IN': 'anushka',    # English (Indian) - Female
    }
    return voice_mapping.get(language_code, 'anushka')

def detect_language_from_text(text):
    """
    Simple language detection based on script and common words.
    Returns appropriate language code for SARVAM AI.
    """
    if not text or not text.strip():
        return 'en-IN'
    
    text = text.strip().lower()
    
    # Detect Hindi (Devanagari script)
    if any('\u0900' <= char <= '\u097F' for char in text):
        return 'hi-IN'
    
    # Detect Bengali script
    if any('\u0980' <= char <= '\u09FF' for char in text):
        return 'bn-IN'
    
    # Detect Gujarati script
    if any('\u0A80' <= char <= '\u0AFF' for char in text):
        return 'gu-IN'
    
    # Detect Tamil script
    if any('\u0B80' <= char <= '\u0BFF' for char in text):
        return 'ta-IN'
    
    # Detect Telugu script
    if any('\u0C00' <= char <= '\u0C7F' for char in text):
        return 'te-IN'
    
    # Detect Malayalam script
    if any('\u0D00' <= char <= '\u0D7F' for char in text):
        return 'ml-IN'
    
    # Check for common Hindi words in Roman script
    hindi_words = ['mera', 'tera', 'uska', 'kya', 'kaun', 'kahan', 'kaise', 'kyun', 'namaste', 'dhanyawad', 'accha', 'theek', 'haan', 'nahin', 'main', 'tum', 'aap']
    if any(word in text for word in hindi_words):
        return 'hi-IN'
    
    # Default to English for Latin script
    return 'en-IN'

def call_gemini_transcription(base64_audio_data, audio_format="flac"):
    """
    Enhanced transcription using Gemini API with FLAC format optimization.
    """
    print("🔄 GEMINI STT (ENHANCED): Starting transcription...")
    try:
        # Enhanced prompt for better transcription
        enhanced_prompt = f"""Please transcribe the speech from this audio file accurately. The audio is in {audio_format.upper()} format optimized for speech recognition.

Follow these guidelines:
1. If the speech is in Hindi, Bengali, Gujarati, Malayalam, Marathi, Tamil, Telugu, Kannada, or any Indian language, transcribe it in that language using appropriate script
2. If the speech is in English, transcribe it in English
3. Listen carefully and transcribe exactly what you hear
4. Only return the transcribed text, nothing else
5. If you cannot clearly hear speech, return "UNCLEAR_AUDIO"
6. If the audio contains no speech, return "NO_SPEECH"
7. Maintain the original language and don't translate"""

        # Determine MIME type based on format
        mime_type = "audio/flac" if audio_format.lower() == "flac" else "audio/wav"
        
        chat_history = [{
            "role": "user", 
            "parts": [
                { "text": enhanced_prompt },
                {
                    "inlineData": {
                        "mimeType": mime_type,
                        "data": base64_audio_data
                    }
                }
            ]
        }]
        
        payload = { 
            "contents": chat_history,
            "generationConfig": {
                "temperature": 0.1,      # Lower temperature for more accurate transcription
                "maxOutputTokens": 500,  # Increased token limit for longer transcriptions
                "topP": 0.8
            }
        }
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={GEMINI_API_KEY}"
        
        print(f"📤 Sending {audio_format.upper()} audio to Gemini API with enhanced prompt...")
        headers = { 'Content-Type': 'application/json' }
        response = requests.post(url, headers=headers, json=payload, timeout=120)  # Increased timeout
        
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ API Error: {response.status_code} - {response.text}")
            return None
            
        result = response.json()
        print(f"📊 Gemini response structure: {list(result.keys())}")
        
        # Enhanced response parsing with better error handling
        if 'candidates' in result and len(result['candidates']) > 0:
            candidate = result['candidates'][0]
            print(f"📊 Candidate keys: {list(candidate.keys())}")
            
            # Check for finish reason
            finish_reason = candidate.get('finishReason', 'unknown')
            print(f"🔍 Finish reason: {finish_reason}")
            
            if finish_reason == 'MAX_TOKENS':
                print("⚠️ Response was truncated due to token limit")
            
            if 'content' in candidate and candidate['content']:
                content = candidate['content']
                if 'parts' in content and len(content['parts']) > 0:
                    part = content['parts'][0]
                    if 'text' in part and part['text']:
                        transcribed_text = part['text'].strip()
                        
                        # Handle special responses
                        if transcribed_text in ["UNCLEAR_AUDIO", "NO_SPEECH"]:
                            print(f"⚠️ Special response: {transcribed_text}")
                            return None
                        
                        print(f"✅ GEMINI STT SUCCESS!")
                        print(f"📝 Transcription: '{transcribed_text}'")
                        return transcribed_text
                    else:
                        print("❌ Empty text in response part")
                        print(f"📊 Part structure: {part}")
                else:
                    print("❌ No parts in content or empty parts")
                    print(f"📊 Content structure: {content}")
            else:
                print("❌ No content in candidate or empty content")
                
        else:
            print("❌ No candidates in Gemini response")
            
        print(f"📊 Full response: {result}")
        return None
        
    except requests.exceptions.Timeout:
        print("💥 GEMINI STT TIMEOUT: Request took too long")
        return None
    except requests.exceptions.RequestException as e:
        print(f"💥 GEMINI STT API ERROR: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"📄 Response content: {e.response.text}")
        return None
    except Exception as e:
        print(f"💥 Unexpected error in Gemini transcription: {e}")
        import traceback
        traceback.print_exc()
        return None

def call_gemini_text_generation(prompt, detected_language="en"):
    """
    Generates a text response from a given prompt using the Gemini API.
    Enhanced to maintain conversation in the detected language.
    """
    print(f"🤖 GEMINI TEXT GENERATION: Starting...")
    print(f"📝 User prompt: '{prompt}'")
    print(f"🌍 Target language: {detected_language}")
    
    try:
        # Create a language-aware system prompt
        language_names = {
            'hi-IN': 'Hindi',
            'bn-IN': 'Bengali',
            'gu-IN': 'Gujarati',
            'ml-IN': 'Malayalam',
            'mr-IN': 'Marathi',
            'ne-IN': 'Nepali',
            'pa-IN': 'Punjabi',
            'ta-IN': 'Tamil',
            'te-IN': 'Telugu',
            'ur-IN': 'Urdu',
            'en-IN': 'English'
        }
        
        language_name = language_names.get(detected_language, 'English')
        print(f"🗣️ Response will be in: {language_name}")
        
        system_prompt = f"""You are a helpful AI assistant. The user is communicating in {language_name}. 
Please respond in the same language ({language_name}) that the user is using. 
Be natural, conversational, and helpful. Keep your responses concise but informative.

User query: {prompt}"""

        print(f"📤 Sending to Gemini API...")
        payload = {
            "contents": [
                { "role": "user", "parts": [{ "text": system_prompt }] }
            ]
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={GEMINI_API_KEY}"
        headers = { 'Content-Type': 'application/json' }
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ API Error: {response.status_code} - {response.text}")
            return None
            
        response.raise_for_status()

        result = response.json()
        text = result['candidates'][0]['content']['parts'][0]['text']
        print(f"✅ GEMINI TEXT GENERATION SUCCESS!")
        print(f"💬 Generated response: '{text}'")
        return text
    except requests.exceptions.RequestException as e:
        print(f"💥 GEMINI TEXT GENERATION API ERROR: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"📄 Response content: {e.response.text}")
        return None
    except Exception as e:
        print(f"💥 Unexpected error in Gemini text generation: {e}")
        return None

def call_gemini_tts(text_to_speak, voice_name="Puck"):
    """
    Converts text to spoken audio using the Gemini TTS API.
    Returns the raw PCM audio data as bytes.
    """
    print(f"Attempting Gemini TTS API call for text: '{text_to_speak}'")
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{
                "parts": [{ "text": text_to_speak }]
            }],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {
                        "prebuiltVoiceConfig": { "voiceName": voice_name }
                    }
                }
            }
        }
        headers = { 'Content-Type': 'application/json' }
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()

        result = response.json()
        audio_data_base64 = result['candidates'][0]['content']['parts'][0]['inlineData']['data']
        print("TTS audio generation successful.")
        return base64.b64decode(audio_data_base64)
    except requests.exceptions.RequestException as e:
        print(f"Error calling Gemini TTS API: {e}")
        return None

def pcm_to_wav(pcm_data, sample_rate=16000, bit_depth=16):
    """
    Converts raw PCM audio bytes to a WAV file format.
    The Gemini TTS API returns L16 PCM audio, which this function
    will wrap in a WAV container.
    """
    with io.BytesIO() as buffer:
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(bit_depth // 8)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(pcm_data)
        return buffer.getvalue()

# --- SOCKET.IO EVENT HANDLERS ---

@socketio.on('connect')
def handle_connect():
    print('🔗 CLIENT CONNECTED:', request.sid)
    print('✅ Connection established successfully')
    emit('status_update', {'message': 'Connected. Press microphone to talk or type a message.'})

@socketio.on('disconnect')
def handle_disconnect():
    print('❌ CLIENT DISCONNECTED:', request.sid)
    print('🔌 Connection closed')

@socketio.on('text_message')
def handle_text_message(data):
    """
    Handles text messages for chat functionality.
    """
    print("\n" + "="*60)
    print("💬 NEW TEXT MESSAGE RECEIVED")
    print("="*60)
    
    text = data.get('text', '').strip()
    if not text:
        emit('error', {'message': 'Empty message received'})
        return
    
    print(f"📝 User text: '{text}'")
    
    # Detect language from text
    detected_language = detect_language_from_text(text)
    print(f"🌍 Detected language: {detected_language}")
    
    # Generate response using Gemini
    try:
        bot_response = call_gemini_text_generation(text, detected_language)
        print(f"🤖 Bot response: '{bot_response}'")
        
        # Send the bot's response back
        emit('bot_response', {'response': bot_response, 'language': detected_language})
        
        # Generate TTS for the response (optional, can be played automatically)
        try:
            print("\n🔊 GENERATING TTS FOR TEXT RESPONSE")
            print("-" * 40)
            
            # Try SARVAM AI TTS first
            tts_audio_data = call_sarvam_tts(bot_response, detected_language)
            
            if not tts_audio_data:
                print("⚠️ SARVAM AI TTS failed, trying Gemini TTS...")
                # Fallback to Gemini TTS
                language_code, voice_name = detect_language_and_get_voice(detected_language)
                tts_audio_data = call_gemini_tts(bot_response, voice_name)
            
            if tts_audio_data:
                print("✅ TTS generated successfully for text response")
                emit('audio_response', tts_audio_data)
            else:
                print("⚠️ TTS generation failed, but text response sent")
                
        except Exception as e:
            print(f"⚠️ TTS generation failed: {e}")
            
    except Exception as e:
        print(f"❌ Error generating text response: {e}")
        emit('error', {'message': 'Failed to generate response. Please try again.'})
        return

@socketio.on('audio_stream')
def handle_audio_stream(data):
    """
    Handles incoming audio stream from the client.
    Uses SARVAM AI for STT and TTS, Gemini for text generation.
    """
    print("\n" + "="*60)
    print("🎤 NEW AUDIO STREAM RECEIVED")
    print("="*60)
    
    # Check if data is binary blob or base64 string
    if hasattr(data, 'read'):
        # It's a blob/file object from browser
        audio_bytes = data.read()
        print(f"📊 Audio blob size: {len(audio_bytes)} bytes")
    elif isinstance(data, str):
        # It's base64 encoded
        print(f"📊 Audio data length: {len(data)} characters")
        try:
            audio_bytes = base64.b64decode(data)
            print(f"✅ Audio decoded successfully: {len(audio_bytes)} bytes")
        except Exception as e:
            print(f"❌ Failed to decode base64: {e}")
            emit('error', {'message': 'Failed to decode audio data'})
            return
    else:
        # Assume it's already bytes
        audio_bytes = data
        print(f"📊 Raw audio data: {len(audio_bytes)} bytes")
    
    # Check for minimum audio length (avoid processing clicks/noise)
    if len(audio_bytes) < 1000:
        print("⚠️ Audio too short - likely just a click")
        emit('status_update', {'message': 'Audio too short. Please speak for at least 1-2 seconds.'})
        return
    
    emit('status_update', {'message': 'Processing your speech...'})

    # Save the received audio data to a temporary file for SARVAM AI
    temp_audio_path = None
    transcription = None
    detected_language = 'en-IN'
    
    print("📝 STEP 1: SPEECH-TO-TEXT PROCESSING")
    print("-" * 40)
    
    try:
        # Create temporary files for audio processing
        print("� Creating temporary audio files...")
        
        # Create WebM file first (original format from browser)
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_webm:
            temp_webm.write(audio_bytes)
            temp_webm_path = temp_webm.name
            print(f"✅ WebM file created: {temp_webm_path} ({len(audio_bytes)} bytes)")
        
        # Create WAV file first (intermediate format)
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_wav:
            temp_wav_path = temp_wav.name
        
        # Create FLAC file (optimal format for STT)
        with tempfile.NamedTemporaryFile(suffix='.flac', delete=False) as temp_flac:
            temp_flac_path = temp_flac.name
        
        conversion_success = False
        try:
            import subprocess
            # Convert WebM to FLAC with optimal parameters for speech recognition
            cmd = [
                'ffmpeg', '-i', temp_webm_path,
                '-acodec', 'flac',       # FLAC codec (smaller, lossless)
                '-ar', '16000',          # 16kHz sample rate (optimal for speech)
                '-ac', '1',              # Mono channel
                '-f', 'flac',            # FLAC format
                '-y',                    # Overwrite output
                temp_flac_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✅ Audio converted WebM→FLAC successfully with ffmpeg")
                temp_audio_path = temp_flac_path
                conversion_success = True
                
                # Check converted file size
                with open(temp_audio_path, 'rb') as f:
                    converted_size = len(f.read())
                print(f"📊 Converted FLAC audio size: {converted_size} bytes")
                
            else:
                print(f"⚠️ FFmpeg FLAC conversion failed: {result.stderr}")
                print("🔄 Trying WAV format as fallback...")
                
                # Fallback to WAV conversion
                cmd_wav = [
                    'ffmpeg', '-i', temp_webm_path,
                    '-acodec', 'pcm_s16le',  # 16-bit PCM
                    '-ar', '16000',          # 16kHz sample rate
                    '-ac', '1',              # Mono channel
                    '-f', 'wav',             # WAV format
                    '-y',                    # Overwrite output
                    temp_wav_path
                ]
                
                result_wav = subprocess.run(cmd_wav, capture_output=True, text=True, timeout=30)
                
                if result_wav.returncode == 0:
                    print("✅ Audio converted WebM→WAV successfully with ffmpeg")
                    temp_audio_path = temp_wav_path
                    conversion_success = True
                    
                    # Check converted file size
                    with open(temp_audio_path, 'rb') as f:
                        converted_size = len(f.read())
                    print(f"📊 Converted WAV audio size: {converted_size} bytes")
                    
                else:
                    print(f"⚠️ FFmpeg WAV conversion also failed: {result_wav.stderr}")
                
        except (FileNotFoundError, subprocess.SubprocessError, subprocess.TimeoutExpired) as e:
            print(f"⚠️ FFmpeg not available or failed: {e}")
            print("🔄 Will try with original WebM format")
        
        # If conversion failed, use original WebM file
        if not conversion_success:
            temp_audio_path = temp_webm_path
            print(f"📁 Using original WebM file: {temp_audio_path}")
        
        # Prioritize Gemini STT since SARVAM AI STT has been consistently failing
        print("🚀 Attempting Gemini Speech-to-Text (Primary)...")
        
        # Convert audio to base64 for Gemini API
        with open(temp_audio_path, 'rb') as audio_file:
            audio_content = audio_file.read()
            audio_base64 = base64.b64encode(audio_content).decode('utf-8')
        
        # Determine audio format for better processing
        audio_format = "flac" if temp_audio_path.endswith('.flac') else "wav"
        
        transcription = call_gemini_transcription(audio_base64, audio_format)
        
        if transcription and transcription.strip():
            print(f"✅ GEMINI STT SUCCESS!")
            print(f"📝 Transcription: '{transcription}'")
            
            # Try to detect language from transcription for better TTS
            detected_language = detect_language_from_text(transcription)
            print(f"🌍 Detected Language: {detected_language}")
        else:
            print("❌ Gemini STT failed, trying SARVAM AI as fallback...")
            # Try SARVAM AI STT as fallback (though it's been failing)
            transcription, detected_language = call_sarvam_stt(temp_audio_path)
            
            if transcription and transcription.strip():
                print(f"✅ SARVAM AI STT SUCCESS (fallback)!")
                print(f"📝 Transcription: '{transcription}'")
                print(f"🌍 Detected Language: {detected_language}")
            else:
                print("❌ Both STT services failed")
                transcription = None
                detected_language = 'en-IN'
        
    except Exception as e:
        print(f"💥 ERROR in audio processing: {e}")
        import traceback
        traceback.print_exc()
        print("🔄 Trying Gemini STT as final fallback...")
        
        # Final fallback to Gemini STT
        try:
            if isinstance(data, str):
                transcription = call_gemini_transcription(data)
            else:
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
                transcription = call_gemini_transcription(audio_base64)
            detected_language = 'en-IN'
            if transcription and transcription.strip():
                print(f"✅ GEMINI STT SUCCESS (final fallback)")
                print(f"📝 Transcription: '{transcription}'")
        except Exception as fallback_error:
            print(f"❌ Final fallback also failed: {fallback_error}")
    
    finally:
        # Clean up temporary files
        for path in [temp_webm_path if 'temp_webm_path' in locals() else None, 
                     temp_wav_path if 'temp_wav_path' in locals() else None,
                     temp_flac_path if 'temp_flac_path' in locals() else None]:
            if path and os.path.exists(path):
                try:
                    os.unlink(path)
                    print(f"🗑️ Cleaned up: {path}")
                except:
                    pass
    
    # Check if we got a meaningful transcription
    if not transcription or not transcription.strip():
        print("❌ ALL STT METHODS FAILED - No transcription available")
        emit('error', {'message': 'Sorry, I couldn\'t understand the audio. Please try speaking more clearly and for longer.'})
        return
    
    # Filter out very short or nonsensical transcriptions
    transcription = transcription.strip()
    if len(transcription) < 2 or transcription.lower() in [
        '[no speech]', '[high-pitched tone]', 'hmm', 'and', 's', 'a', 'the', 'um', 'uh'
    ]:
        print(f"⚠️ Transcription too short or appears to be noise: '{transcription}'")
        emit('status_update', {'message': 'Please speak more clearly with a complete sentence. Try again.'})
        return

    print(f"\n📢 FINAL TRANSCRIPTION: '{transcription}'")
    print(f"🌍 DETECTED LANGUAGE: {detected_language}")
    
    # Send transcription to chat history
    emit('transcription_received', {'transcription': transcription, 'language': detected_language})
    emit('status_update', {'message': f'I heard: "{transcription}". Thinking...'})
    
    print("\n📝 STEP 2: TEXT GENERATION")
    print("-" * 40)
    
    # Generate a text response using Gemini with language context
    print("🤖 Sending to Gemini for response generation...")
    gemini_response = call_gemini_text_generation(transcription, detected_language)
    if not gemini_response:
        print("❌ GEMINI TEXT GENERATION FAILED")
        emit('error', {'message': 'An internal error occurred while generating a response.'})
        return

    print(f"✅ GEMINI RESPONSE GENERATED")
    print(f"💬 Response: '{gemini_response}'")
    
    # Send bot response to chat history
    emit('bot_response', {'response': gemini_response, 'language': detected_language})
    emit('status_update', {'message': 'Generating speech...'})

    print("\n🔊 STEP 3: TEXT-TO-SPEECH PROCESSING")
    print("-" * 40)
    
    # Convert the text response to speech using SARVAM AI
    voice_speaker = detect_language_and_get_voice(detected_language)
    print(f"🎭 Selected voice for {detected_language}: {voice_speaker}")
    
    print("🚀 Attempting SARVAM AI Text-to-Speech...")
    tts_audio_data = call_sarvam_tts(gemini_response, detected_language, voice_speaker)
    
    # Fallback to Gemini TTS if SARVAM AI TTS fails
    if not tts_audio_data:
        print("❌ SARVAM AI TTS failed, trying Gemini TTS as fallback...")
        tts_audio_data_pcm = call_gemini_tts(gemini_response)
        if tts_audio_data_pcm:
            print("✅ GEMINI TTS SUCCESS (fallback)")
            tts_audio_data = pcm_to_wav(tts_audio_data_pcm)
        else:
            print("❌ GEMINI TTS ALSO FAILED")
    else:
        print("✅ SARVAM AI TTS SUCCESS")
    
    if not tts_audio_data:
        print("❌ ALL TTS METHODS FAILED")
        emit('error', {'message': 'Could not generate audio response.'})
        return

    print(f"🎵 Audio generated successfully: {len(tts_audio_data)} bytes")
    print("\n📤 STEP 4: SENDING RESPONSE TO CLIENT")
    print("-" * 40)
    
    # Send the audio response back to the client
    emit('audio_response', tts_audio_data)
    print("✅ Audio response sent to client")
    print("🎉 CONVERSATION CYCLE COMPLETED SUCCESSFULLY!")
    print("="*60)

if __name__ == '__main__':
    # Print startup information and validate API keys
    print("\n" + "="*60)
    print("🚀 SARVAM AI VOICE BOT STARTING UP")
    print("="*60)
    
    # Validate API keys
    print("🔑 API KEY VALIDATION:")
    print("-" * 30)
    
    if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
        print("✅ Gemini API Key: LOADED")
    else:
        print("❌ Gemini API Key: MISSING")
    
    if SARVAM_API_KEY and SARVAM_API_KEY != "your_sarvam_api_key_here":
        print("✅ SARVAM AI API Key: LOADED")
    else:
        print("⚠️  SARVAM AI API Key: MISSING (will use Gemini fallback)")
    
    print("\n🌍 SUPPORTED LANGUAGES:")
    print("-" * 30)
    languages = [
        "Hindi (हिंदी)", "Bengali (বাংলা)", "Gujarati (ગુજરાતી)",
        "Malayalam (മലയാളം)", "Marathi (मराठी)", "Tamil (தமிழ்)",
        "Telugu (తెలుగు)", "Punjabi (ਪੰਜਾਬੀ)", "Urdu (اردو)", "English"
    ]
    for i, lang in enumerate(languages, 1):
        print(f"  {i:2d}. {lang}")
    
    print("\n🎯 CONVERSATION FLOW:")
    print("-" * 30)
    print("  1. 🎤 User speaks in any supported language")
    print("  2. 🔍 SARVAM AI detects language & transcribes")
    print("  3. 🤖 Gemini generates response in same language")
    print("  4. 🔊 SARVAM AI converts to speech in same language")
    print("  5. ▶️  User hears response in their language")
    
    print(f"\n🌐 Server starting on: http://localhost:5000")
    print("🎤 Open the URL in your browser and start talking!")
    print("="*60)
    
    # To run:
    # 1. Ensure all dependencies are installed, including `waitress` and `gevent`.
    # 2. Set your GEMINI_API_KEY as an environment variable or replace 'YOUR_GEMINI_API_KEY_HERE'.
    # 3. Make sure the `index.html` file is located in a folder named `templates` in the same directory as this file.
    # 4. Run this script using `waitress` for better stability:
    #    `waitress-serve --listen=0.0.0.0:5000 app:app`
    #    Alternatively, for local testing you can use:
    #    `socketio.run(app, debug=True, host='0.0.0.0', port=5000)`
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)

