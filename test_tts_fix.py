#!/usr/bin/env python3
"""
Test script to verify TTS functionality after fixes
"""

import sys
import os

# Add paths for proper imports
sys.path.insert(0, 'src')
sys.path.insert(0, 'index-tts')

# Set PYTHONPATH
os.environ['PYTHONPATH'] = '/mnt/d/ARCHER_SWARM/index-tts:/mnt/d/ARCHER_SWARM/src'

def test_gpu_acceleration():
    """Test GPU acceleration"""
    print("=== Testing GPU Acceleration ===")
    try:
        import torch
        print(f"✅ PyTorch Version: {torch.__version__}")
        print(f"✅ CUDA Available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"✅ CUDA Device Count: {torch.cuda.device_count()}")
            print(f"✅ CUDA Device Name: {torch.cuda.get_device_name(0)}")
            return True
        else:
            print("❌ CUDA not available")
            return False
    except Exception as e:
        print(f"❌ GPU test failed: {e}")
        return False

def test_indextts_import():
    """Test IndexTTS import"""
    print("\n=== Testing IndexTTS Import ===")
    try:
        import indextts
        print("✅ IndexTTS import successful")
        return True
    except Exception as e:
        print(f"❌ IndexTTS import failed: {e}")
        return False

def test_tts_manager():
    """Test TTS Manager"""
    print("\n=== Testing TTS Manager ===")
    try:
        # Import platform utils first
        from platform_utils import play_audio_file
        
        # Now import TTS manager
        from voice.tts import get_tts_manager
        
        manager = get_tts_manager()
        engines = manager.get_available_engines()
        print(f"✅ Available Engines: {[e.value for e in engines]}")
        print(f"✅ Current Engine: {manager.current_engine.value}")
        
        # Test engine info
        info = manager.get_engine_info()
        print(f"✅ Engine Info: {info}")
        
        return True
    except Exception as e:
        print(f"❌ TTS Manager test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("ARCHER TTS System - Post-Fix Verification")
    print("=" * 50)
    
    results = []
    
    # Test 1: GPU Acceleration
    results.append(("GPU Acceleration", test_gpu_acceleration()))
    
    # Test 2: IndexTTS Import
    results.append(("IndexTTS Import", test_indextts_import()))
    
    # Test 3: TTS Manager
    results.append(("TTS Manager", test_tts_manager()))
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY:")
    print("=" * 50)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    if all_passed:
        print("🎉 ALL TESTS PASSED! GPU acceleration and TTS are working.")
    else:
        print("⚠️  Some tests failed. Check the output above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)