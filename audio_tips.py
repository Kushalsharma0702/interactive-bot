#!/usr/bin/env python3
"""
Audio Recording Tips and Test Script
This helps you get better audio quality for the voice bot.
"""

def print_audio_tips():
    """Print comprehensive audio recording tips"""
    print("🎤 AUDIO RECORDING OPTIMIZATION GUIDE")
    print("="*60)
    
    print("\n🔥 CRITICAL SUCCESS FACTORS:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("1. 📏 DISTANCE: Get 2-3 inches from your microphone")
    print("2. 🔊 VOLUME: Speak loudly and clearly")
    print("3. ⏱️  DURATION: Record for 5-8 seconds minimum")
    print("4. 🗣️  CONTENT: Use complete sentences, not single words")
    print("5. 🔇 QUIET: Eliminate ALL background noise")
    
    print("\n✅ PROVEN TEST PHRASES:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🇺🇸 English: 'Hello, this is a comprehensive test of the voice recognition system'")
    print("🇮🇳 Hindi: 'नमस्ते, मैं इस वॉइस बॉट का परीक्षण कर रहा हूँ और यह बहुत अच्छा है'")
    print("🇮🇳 Tamil: 'வணக்கம், நான் இந்த குரல் பொட் டெஸ்ட் செய்து கொண்டிருக்கிறேன்'")
    print("🇮🇳 Bengali: 'নমস্কার, আমি এই ভয়েস বট পরীক্ষা করছি এবং এটি খুবই ভালো'")
    
    print("\n⚠️ COMMON MISTAKES TO AVOID:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("❌ DON'T say: 'Hi', 'Test', 'Hello' (too short)")
    print("❌ DON'T record with music/TV in background")
    print("❌ DON'T speak from across the room")
    print("❌ DON'T record for less than 3 seconds")
    print("❌ DON'T speak too quietly or too fast")
    
    print("\n🎯 STEP-BY-STEP RECORDING PROCESS:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("1. 🌐 Open http://localhost:5000 in Chrome/Firefox")
    print("2. 🔓 Allow microphone permissions when prompted")
    print("3. 🎤 Position yourself 2-3 inches from microphone")
    print("4. 🔴 Click the red microphone button ONCE")
    print("5. ⏸️  Wait 1 full second before speaking")
    print("6. 🗣️  Say a complete test phrase loudly and clearly")
    print("7. ⏹️  Click the button again to stop recording")
    print("8. ⏳ Wait patiently for processing (10-15 seconds)")
    print("9. 🔊 Listen to the response")
    
    print("\n🔧 TROUBLESHOOTING IF STILL FAILING:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("• 🎚️  Check system microphone volume (should be 80%+)")
    print("• 🎧 Test microphone in other apps first")
    print("• 🌐 Try different browser (Chrome works best)")
    print("• 📱 Try using phone/tablet instead of laptop")
    print("• 🎤 Use external microphone if laptop mic is poor")
    print("• 🔄 Refresh page and try again")
    
    print("\n🎉 SUCCESS INDICATORS:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("✅ You'll see: 'I heard: [your text]. Thinking...'")
    print("✅ Bot will respond in same language you used")
    print("✅ Audio conversion shows 100KB+ file sizes")
    print("✅ Terminal shows transcription success messages")

def print_technical_details():
    """Print technical details for debugging"""
    print("\n🔍 TECHNICAL DEBUGGING INFO:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("• Audio Format: WebM → WAV conversion (16kHz, mono)")
    print("• STT Order: Gemini Primary → SARVAM AI Fallback")
    print("• File Sizes: 1-2KB WebM → 100-200KB WAV is normal")
    print("• Processing: 10-15 seconds total is expected")
    print("• Languages: Auto-detected by script or STT service")
    
    print("\n📊 WHAT THE LOGS MEAN:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("✅ 'Audio converted WebM→WAV successfully' = Good")
    print("⚠️ 'NO_SPEECH' or empty transcript = Audio quality issue")
    print("✅ 'GEMINI STT SUCCESS' = Transcription worked")
    print("❌ 'ALL STT METHODS FAILED' = Need better audio")
    print("✅ 'SARVAM AI TTS' with KB response = Speech generated")

def main():
    """Main function"""
    print_audio_tips()
    print_technical_details()
    
    print("\n" + "="*60)
    print("🚀 VOICE BOT IS READY!")
    print("🌐 Go to: http://localhost:5000")
    print("🎤 Follow the tips above for best results!")
    print("="*60)

if __name__ == "__main__":
    main()
