# 🎤 SARVAM AI Voice Bot

An intelligent voice bot that supports **10+ Indian languages** using SARVAM AI for speech processing and Google Gemini for natural language understanding.

## 🌟 Features

- **Multi-language Support**: Hindi, Bengali, Gujarati, Malayalam, Marathi, Tamil, Telugu, Punjabi, Urdu, and English
- **Auto-language Detection**: Automatically detects the language you're speaking
- **Natural Conversations**: Responds in the same language you use
- **Native Voices**: Uses SARVAM AI's native Indian language voices
- **Real-time Processing**: Fast speech-to-text and text-to-speech conversion

## 🚀 Quick Start

### 1. Get API Keys

#### SARVAM AI API Key
1. Visit [SARVAM AI Dashboard](https://dashboard.sarvam.ai/)
2. Sign up or log in
3. Create a new API key
4. Copy the key

#### Gemini API Key
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new API key
3. Copy the key

### 2. Setup Environment

1. **Clone or download** this project
2. **Update the `.env` file** with your API keys:
   ```
   GEMINI_API_KEY="your_gemini_api_key_here"
   SARVAM_API_KEY="your_sarvam_api_key_here"
   ```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

### 5. Open in Browser

Navigate to: `http://localhost:5000`

## 🗣️ How to Use

1. **Click the microphone button** to start recording
2. **Speak in any supported language** (Hindi, Tamil, Bengali, etc.)
3. **Click again to stop** recording
4. **Listen to the response** in the same language!

## 🌐 Supported Languages

| Language | Code | Voice |
|----------|------|--------|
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

## 🎯 Example Conversations

### Hindi
- **You**: "नमस्ते, आप कैसे हैं?"
- **Bot**: "नमस्ते! मैं बिल्कुल ठीक हूँ। आप कैसे हैं? मैं आपकी क्या सहायता कर सकता हूँ?"

### Tamil
- **You**: "வணக்கம், உங்கள் பெயர் என்ன?"
- **Bot**: "வணக்கம்! நான் ஒரு AI உதவியாளர். உங்களுக்கு எப்படி உதவ முடியும்?"

### Bengali
- **You**: "আপনি কেমন আছেন?"
- **Bot**: "আমি ভালো আছি, ধন্যবাদ! আপনাকে কীভাবে সাহায্য করতে পারি?"

## 🔧 Technical Architecture

```
Frontend (HTML/JS) → WebSocket → Flask Backend
                                     ↓
                              Audio Processing
                                     ↓
                     ┌─────────────────────────────┐
                     │                             │
                     ▼                             ▼
               SARVAM AI STT                 Gemini STT
            (Indian Languages)              (Fallback)
                     │                             │
                     └─────────────┬───────────────┘
                                   ▼
                             Text Processing
                                   ▼
                            Gemini LLM
                        (Language-aware)
                                   ▼
                     ┌─────────────────────────────┐
                     │                             │
                     ▼                             ▼
               SARVAM AI TTS                 Gemini TTS
            (Indian Languages)              (Fallback)
                     │                             │
                     └─────────────┬───────────────┘
                                   ▼
                            Audio Response
```

## 📁 Project Structure

```
assistant/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── setup.py           # Setup script
├── .env               # API keys (create this)
├── README.md          # This file
├── templates/
│   └── index.html     # Frontend interface
└── static/
    ├── css/
    │   └── style.css  # Styling
    └── js/
        └── main.js    # Client-side logic
```

## 🔑 Environment Variables

Create a `.env` file with:

```bash
GEMINI_API_KEY="your_gemini_api_key_here"
SARVAM_API_KEY="your_sarvam_api_key_here"
```

## 🐛 Troubleshooting

### Common Issues

1. **Microphone not working**
   - Check browser permissions
   - Ensure HTTPS (or localhost)

2. **API Key errors**
   - Verify keys in `.env` file
   - Check API key validity

3. **Audio not playing**
   - Check browser audio settings
   - Try different browser

4. **Language detection issues**
   - Speak clearly
   - Try shorter phrases first

### Debug Mode

To run in debug mode with detailed logs:

```bash
python app.py
```

Check the console for detailed API call logs.

## 📊 API Limits

### SARVAM AI
- **STT**: Check your dashboard for limits
- **TTS**: Check your dashboard for limits

### Google Gemini
- **Free tier**: 15 requests per minute
- **Paid tier**: Higher limits

## 🛠️ Customization

### Adding New Languages

1. Update `detect_language_and_get_voice()` function
2. Add language code mapping
3. Test with SARVAM AI documentation

### Changing Voices

Update the voice mapping in `detect_language_and_get_voice()`:

```python
voice_mapping = {
    'hi-IN': 'Abhilash',  # Male voice for Hindi
    'ta-IN': 'Karun',     # Male voice for Tamil
    # ... other mappings
}
```

## 📝 License

This project is open source. Feel free to modify and distribute.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

- **SARVAM AI**: [Discord Community](https://discord.gg/5rAsykttcs)
- **Issues**: Create a GitHub issue
- **Email**: Contact the maintainer

---

**Made with ❤️ for the Indian developer community**
