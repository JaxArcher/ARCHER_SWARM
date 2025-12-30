#!/usr/bin/env python3
"""
Test script to verify ARCHER launch fixes are working
"""

import sys
import subprocess
import os

def test_torchaudio_compatibility():
    """Test that torchaudio compatibility fix works"""
    print("Testing torchaudio compatibility...")
    
    try:
        import src.compatibility
        import torchaudio
        
        if hasattr(torchaudio, 'list_audio_backends'):
            backends = torchaudio.list_audio_backends()
            print(f" torchaudio.list_audio_backends() works: {backends}")
            return True
        else:
            print(" torchaudio.list_audio_backends() missing")
            return False
    except Exception as e:
        print(f" torchaudio compatibility test failed: {e}")
        return False

def test_speechbrain_import():
    """Test that SpeechBrain can import with the fix"""
    print("Testing SpeechBrain import...")
    
    try:
        import src.compatibility
        from speechbrain.inference.speaker import EncoderClassifier
        print(" SpeechBrain import successful")
        return True
    except Exception as e:
        print(f" SpeechBrain import failed: {e}")
        return False

def test_voice_pipeline():
    """Test that voice pipeline can import"""
    print("Testing voice pipeline...")
    
    try:
        import src.compatibility
        from src.voice.voice_pipeline import VoicePipeline
        print(" Voice pipeline import successful")
        return True
    except Exception as e:
        print(f" Voice pipeline import failed: {e}")
        return False

def test_main_import():
    """Test that main module can import"""
    print("Testing main module...")
    
    try:
        import src.compatibility
        import src.main
        print(" Main module import successful")
        return True
    except Exception as e:
        print(f" Main module import failed: {e}")
        return False

def main():
    """Run all tests"""
    print("ARCHER Launch Fix Verification")
    print("=" * 40)
    
    tests = [
        test_torchaudio_compatibility,
        test_speechbrain_import,
        test_voice_pipeline,
        test_main_import
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 40)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print(" All launch fixes verified! ARCHER should launch successfully.")
        return 0
    else:
        print(" Some tests failed. Check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())