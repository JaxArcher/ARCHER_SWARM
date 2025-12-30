#!/usr/bin/env python3
"""
Simple test script for IndexTTS2 integration
"""
import sys
import os

# Add paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'index-tts'))

try:
    from indextts.infer_v2 import IndexTTS2
    print("IndexTTS2 import successful")

    # Test initialization (this might take time)
    print("Initializing IndexTTS2...")
    tts = IndexTTS2()
    print("IndexTTS2 initialized successfully")

    # Test inference
    voice_prompt = os.path.join(os.path.dirname(__file__), '..', '..', 'index-tts', 'examples', 'voice_01.wav')
    if os.path.exists(voice_prompt):
        print(f"Testing inference with voice prompt: {voice_prompt}")
        result = tts.infer(spk_audio_prompt=voice_prompt, text="Hello world", output_path="test_output.wav")
        print("Inference completed successfully")
    else:
        print(f"Voice prompt not found: {voice_prompt}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()