#!/usr/bin/env python3
"""
Quick F5-TTS API Test
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

def test_f5tts():
    """Test F5-TTS API directly."""
    try:
        print("Testing F5-TTS import...")
        from f5_tts.api import F5TTS
        print("✅ F5-TTS import successful")
        
        print("Testing F5-TTS initialization...")
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {device}")
        
        # Test basic initialization
        model = F5TTS(
            model="F5TTS_v1_Base",
            ckpt_file="ckpts/model_last.pt",
            vocab_file="ckpts/vocab.txt",
            device=device,
            use_ema=True
        )
        print("✅ F5-TTS initialization successful")
        
        print("✅ F5-TTS API working correctly")
        return True
        
    except Exception as e:
        print(f"❌ F5-TTS API test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("F5-TTS API Test")
    print("=" * 40)
    success = test_f5tts()
    if success:
        print("\n🎉 F5-TTS is ready!")
    else:
        print("\n❌ F5-TTS needs to be fixed")