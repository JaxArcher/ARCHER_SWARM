#!/usr/bin/env python3
"""
Test TTS functionality with Coqui engine
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.voice.tts import get_tts_manager, TTSEngine

def test_tts_coqui():
    """Test TTS functionality with Coqui engine"""
    try:
        print("🎙️  Testing TTS services with Coqui engine...")
        
        # Get TTS manager
        tts = get_tts_manager()
        
        # Switch to Coqui engine
        print("🔧 Switching to Coqui TTS engine...")
        tts.switch_engine(TTSEngine.COQUI_TTS)
        
        # Get engine info
        info = tts.get_engine_info()
        print(f"📋 TTS Engine Info:")
        print(f"   Current Engine: {info['current_engine']}")
        print(f"   Available Engines: {info['available_engines']}")
        
        # Test speech
        test_text = "Hello, this is a test of the ARCHER text-to-speech system using Coqui."
        print(f"🔊 Testing speech with text: '{test_text}'")
        
        success = tts.speak(test_text)
        
        if success:
            print("✅ TTS test successful!")
            return True
        else:
            print("❌ TTS test failed!")
            return False
            
    except Exception as e:
        print(f"💥 TTS test error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_tts_coqui()