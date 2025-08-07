# 🗣️ Multi-Language Voice Bot with SARVAM AI + Gemini

An interactive voice bot that supports **10+ Indian languages** using SARVAM AI for speec## 💡 Usage Examples

**For best results, try these longer phrases:**

- **English**: "Hello, how are you today? I would like to test this voice bot."
- **Hindi**: "नमस्ते, मेरा नाम राज है। मैं आपसे बात करना चाहता हूँ।"
- **Bengali**: "আমার নাম রহিম। আমি ভালো আছি। আপনি কেমন আছেন?"
- **Tamil**: "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்? என் பெயர் முருகன்।"

**❌ Avoid these (too short):**
- "Hi", "Hello", "Test", "नमस्ते" (single words)

**✅ Use these instead:**
- Complete sentences with 5+ words
- Clear pronunciation
- No background noise

## 🚀 Quick Testing Steps

1. **Open your browser** and go to `http://localhost:5000`
2. **Allow microphone permissions** when prompted
3. **Click the red microphone button** 
4. **Wait 1 second** then say: **"Hello, this is a test of the voice bot system"**
5. **Click the button again** to stop recording
6. **Wait for processing** (you'll see status updates)
7. **Listen to the response**

If this works, try other languages!ing and Gemini for intelligent responses.

## ✨ Features

- 🎤 **Speech-to-Text** with automatic language detection (SARVAM AI)
- 🤖 **Intelligent responses** that maintain conversation context (Gemini)
- 🔊 **Text-to-Speech** with native Indian language voices (SARVAM AI)
- 🌍 **Multi-language support**: Hindi, Bengali, Gujarati, Malayalam, Marathi, Tamil, Telugu, Punjabi, Urdu, English
- 🔄 **Smart fallbacks** - if SARVAM AI fails, automatically uses Gemini
- 📊 **Detailed logging** - see exactly what's happening in the terminal

## 🎯 How It Works

1. **User speaks** in any supported language (e.g., "नमस्ते कैसे हैं आप?")
2. **SARVAM AI detects** the language and transcribes the speech
3. **Gemini generates** a contextual response in the same language
4. **SARVAM AI converts** the response back to speech
5. **User hears** the response in their original language

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get API Keys

- **Gemini API**: https://aistudio.google.com/app/apikey
- **SARVAM AI API**: https://dashboard.sarvam.ai/

### 3. Configure Environment

Edit the `.env` file:

```bash
GEMINI_API_KEY="your_actual_gemini_key_here"
SARVAM_API_KEY="your_actual_sarvam_key_here"
```

### 4. Test Your Setup

```bash
python test_apis.py
```

### 5. Run the Voice Bot

```bash
python app.py
```

### 6. Start Talking!

Open http://localhost:5000 in your browser and click the microphone button.

## 🌍 Supported Languages

| Language | Code | Voice |
|----------|------|-------|
| Hindi | hi-IN | Anushka |
| Bengali | bn-IN | Vidya |
| Gujarati | gu-IN | Manisha |
| Malayalam | ml-IN | Arya |
| Marathi | mr-IN | Anushka |
| Tamil | ta-IN | Arya |
| Telugu | te-IN | Vidya |
| Punjabi | pa-IN | Anushka |
| Urdu | ur-IN | Anushka |
| English | en-IN | Anushka |

## 🔧 Troubleshooting

### 🎤 **Most Common Issue: Audio Quality**

If you see transcriptions like `[electronic tone]`, `[no speech]`, or empty results:

**✅ GOOD NEWS**: Your system is working! The issue is audio input quality.

**Quick Fixes:**
1. **Get closer to microphone** (2-3 inches from your mouth)
2. **Speak louder and more clearly**
3. **Test this exact phrase**: "Hello, this is a test of the voice recognition system"
4. **Record for 4-5 seconds minimum**
5. **Eliminate background noise** (close music, other apps)
6. **Check microphone volume** (should be 70%+ in system settings)

### Recording Tips 🎤
1. **Click the microphone button once** to start
2. **Wait 1 second** before speaking (browser needs to initialize)
3. **Speak directly into microphone** with clear pronunciation
4. **Use complete sentences** - avoid single words like "Hi" or "Test"
5. **Click again to stop** after finishing your sentence
6. **Wait for processing** - don't click repeatedly

### Audio Issues ⚠️ **IMPORTANT**
- **Speak for at least 3-4 seconds** - Short recordings often fail
- **Use good quality microphone** - Built-in laptop mics may not work well
- **Allow microphone permissions** - Browser must have access
- **Try different browsers** - Chrome/Firefox work best
- **Test microphone first** in other apps (system voice recorder)

### API Key Issues
- Run `python test_apis.py` to verify your API keys
- Check the terminal logs for detailed error messages

### Language Detection Issues
- **Start with English** first to test the system
- **Then try Hindi**: "नमस्ते, मेरा नाम राज है"
- **Avoid background music or noise**
- SARVAM AI works best with clear, single-language speech

### Common Error Solutions

**"Empty transcript" errors:**
```bash
# Test with longer, clearer speech
# Try: "Hello, this is a test of the voice bot system"
# Instead of: "Hi" or "Test"
```

**Browser permission errors:**
- Check browser settings for microphone access
- Try `https://localhost:5000` instead of `http://` for some browsers
- Clear browser cache and reload

**Connection errors:**
- Make sure the server is running: `python app.py`
- Check firewall settings
- Try different port: Edit app.py and change port to 8000

## 📊 Terminal Logs

The bot provides detailed logging to help you understand what's happening:

```
🎤 NEW AUDIO STREAM RECEIVED
📊 Audio data length: 50432 characters
🔄 Decoding base64 audio data...
✅ Audio decoded successfully: 25216 bytes
🚀 Attempting SARVAM AI Speech-to-Text...
✅ SARVAM STT SUCCESS!
📝 Transcription: 'नमस्ते, आप कैसे हैं?'
🌍 Detected Language: hi-IN
🤖 Sending to Gemini for response generation...
✅ GEMINI RESPONSE GENERATED
💬 Response: 'नमस्ते! मैं ठीक हूँ, धन्यवाद। आप कैसे हैं?'
🎭 Selected voice for hi-IN: Anushka
🚀 Attempting SARVAM AI Text-to-Speech...
✅ SARVAM AI TTS SUCCESS!
🎵 Audio size: 156248 bytes
✅ Audio response sent to client
🎉 CONVERSATION CYCLE COMPLETED SUCCESSFULLY!
```

## 💡 Usage Examples

Try saying:
- **Hindi**: "नमस्ते, मेरा नाम राज है"
- **Bengali**: "আমার নাম রহিম"
- **Tamil**: "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?"
- **English**: "Hello, how are you today?"

The bot will respond in the same language you used!

---

**Powered by SARVAM AI 🇮🇳 + Google Gemini 🤖**
