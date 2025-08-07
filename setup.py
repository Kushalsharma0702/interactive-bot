#!/usr/bin/env python3
"""
Setup script for SARVAM AI Voice Bot
This script helps you set up the environment and API keys.
"""

import os
import sys

def setup_environment():
    """Setup the environment for the voice bot."""
    print("🚀 Setting up SARVAM AI Voice Bot...")
    print()
    
    # Check if .env file exists
    env_file = ".env"
    if not os.path.exists(env_file):
        print("❌ .env file not found!")
        return False
    
    print("✅ .env file found")
    
    # Read current .env file
    with open(env_file, 'r') as f:
        content = f.read()
    
    # Check for API keys
    gemini_key_set = "AIzaSy" in content and len(content.split('GEMINI_API_KEY=')[1].split('\n')[0].strip('"')) > 20
    sarvam_key_set = "your_sarvam_api_key_here" not in content
    
    print("\n📋 API Key Status:")
    print(f"   Gemini API Key: {'✅ Set' if gemini_key_set else '❌ Not set'}")
    print(f"   SARVAM API Key: {'✅ Set' if sarvam_key_set else '❌ Not set'}")
    
    if not gemini_key_set or not sarvam_key_set:
        print("\n🔑 You need to set up your API keys:")
        if not gemini_key_set:
            print("   1. Get Gemini API key from: https://aistudio.google.com/app/apikey")
        if not sarvam_key_set:
            print("   2. Get SARVAM AI API key from: https://dashboard.sarvam.ai/")
        print("   3. Update the keys in your .env file")
        return False
    
    print("\n🌐 Supported Languages:")
    languages = [
        "🇮🇳 Hindi (हिंदी)",
        "🇮🇳 Bengali (বাংলা)", 
        "🇮🇳 Gujarati (ગુજરાતી)",
        "🇮🇳 Malayalam (മലയാളം)",
        "🇮🇳 Marathi (मराठी)",
        "🇮🇳 Tamil (தமிழ்)",
        "🇮🇳 Telugu (తెలుగు)",
        "🇮🇳 Punjabi (ਪੰਜਾਬੀ)",
        "🇮🇳 Urdu (اردو)",
        "🇬🇧 English"
    ]
    
    for lang in languages:
        print(f"   • {lang}")
    
    print("\n✨ Features:")
    print("   • Auto-language detection")
    print("   • Natural conversation in detected language")
    print("   • Native Indian language voices")
    print("   • Powered by SARVAM AI + Gemini")
    
    return True

def main():
    """Main setup function."""
    if setup_environment():
        print("\n🎉 Setup complete! Your voice bot is ready.")
        print("\n🚀 To start the bot:")
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Run the bot: python app.py")
        print("   3. Open http://localhost:5000 in your browser")
        print("\n💡 Tips:")
        print("   • Speak clearly in any supported language")
        print("   • The bot will respond in the same language you use")
        print("   • Try saying 'नमस्ते' (Hindi) or 'வணக्कम्' (Tamil)")
    else:
        print("\n❌ Setup incomplete. Please fix the issues above and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()
