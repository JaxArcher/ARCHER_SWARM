#!/usr/bin/env python3
"""
Simple TTS test script
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

try:
    from src.voice.tts import get_tts_manager

    tts = get_tts_manager()
    info = tts.get_engine_info()
    print(f"TTS Manager initialized: {info}")

    # Test speak
    success = tts.speak("Hello, this is a test of the ARCHER text to speech system.")
    if success:
        print("TTS test successful")
    else:
        print("TTS test failed")

except Exception as e:
    print(f"TTS error: {e}")
    import traceback

    traceback.print_exc()
