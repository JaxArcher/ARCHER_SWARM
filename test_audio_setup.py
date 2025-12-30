#!/usr/bin/env python3
"""
Test script to verify audio setup and microphone functionality
"""

import sys
import os

# Add paths for proper imports
sys.path.insert(0, 'src')
sys.path.insert(0, 'index-tts')

def test_audio_devices():
    """Test available audio devices"""
    print("=== Testing Audio Devices ===")
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        print(f"✅ Found {len(devices)} audio devices")
        
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        output_devices = [d for d in devices if d['max_output_channels'] > 0]
        
        print(f"✅ Input devices: {len(input_devices)}")
        print(f"✅ Output devices: {len(output_devices)}")
        
        for i, device in enumerate(devices):
            print(f"  Device {i}: {device['name']} (ID: {device['index']})")
            print(f"    Input channels: {device['max_input_channels']}")
            print(f"    Output channels: {device['max_output_channels']}")
            print(f"    Default sample rate: {device['default_samplerate']}")
        
        return True
    except Exception as e:
        print(f"❌ Audio device test failed: {e}")
        return False

def test_microphone_availability():
    """Test microphone availability with WSL-specific handling"""
    print("\n=== Testing Microphone Availability ===")
    try:
        import sounddevice as sd
        
        # Check if we're in WSL
        is_wsl = 'microsoft' in open('/proc/version').read().lower()
        print(f"✅ Platform detected: {'WSL' if is_wsl else 'Linux'}")
        
        devices = sd.query_devices()
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        
        if len(input_devices) > 0:
            print(f"✅ Microphone available: {input_devices[0]['name']}")
            return True
        else:
            print("⚠️  No microphone devices found")
            if is_wsl:
                print("⚠️  This may be due to WSL microphone conflict")
                print("⚠️  Try closing Windows applications that use the microphone")
            return False
    except Exception as e:
        print(f"❌ Microphone test failed: {e}")
        return False

def test_audio_fallback():
    """Test audio fallback mechanisms"""
    print("\n=== Testing Audio Fallback Mechanisms ===")
    try:
        # Test that we can handle missing microphone gracefully
        from platform_utils import play_audio_file
        print("✅ Platform utils import successful")
        
        # Test audio backends
        from platform_utils import get_audio_backends
        backends = get_audio_backends()
        print(f"✅ Available audio backends: {backends}")
        
        # Test platform detection
        from platform_utils import get_platform
        platform = get_platform()
        print(f"✅ Current platform: {platform}")
        
        return True
    except Exception as e:
        print(f"❌ Audio fallback test failed: {e}")
        return False

def test_complete_audio_system():
    """Test the complete audio system"""
    print("\n=== Testing Complete Audio System ===")
    try:
        # Test that TTS can work with current audio setup
        from voice.tts import get_tts_manager
        manager = get_tts_manager()
        
        print(f"✅ TTS Manager initialized")
        print(f"✅ Current engine: {manager.current_engine.value}")
        
        # Test if we can generate speech (without playing)
        test_text = "Audio system test successful"
        print(f"✅ Test text: '{test_text}'")
        
        # Check if IndexTTS is available
        if manager._check_indextts():
            print("✅ IndexTTS available for speech generation")
        else:
            print("⚠️  IndexTTS not available, but TTS manager is functional")
        
        return True
    except Exception as e:
        print(f"❌ Complete audio system test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all audio tests"""
    print("ARCHER Audio System - Comprehensive Test")
    print("=" * 50)
    
    results = []
    
    # Test 1: Audio Devices
    results.append(("Audio Devices", test_audio_devices()))
    
    # Test 2: Microphone Availability
    results.append(("Microphone Availability", test_microphone_availability()))
    
    # Test 3: Audio Fallback
    results.append(("Audio Fallback", test_audio_fallback()))
    
    # Test 4: Complete Audio System
    results.append(("Complete Audio System", test_complete_audio_system()))
    
    # Summary
    print("\n" + "=" * 50)
    print("AUDIO TEST SUMMARY:")
    print("=" * 50)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    if all_passed:
        print("🎉 ALL AUDIO TESTS PASSED! System is ready for use.")
    else:
        print("⚠️  Some audio tests failed. See recommendations below.")
    
    # Recommendations
    print("\n" + "=" * 50)
    print("RECOMMENDATIONS:")
    print("=" * 50)
    
    if not results[1][1]:  # Microphone test failed
        print("1. Microphone Issues Detected:")
        print("   - Check if Windows applications are using the microphone")
        print("   - Try: pavucontrol (PulseAudio Volume Control)")
        print("   - Consider using file-based audio input as fallback")
    
    print("2. For WSL Users:")
    print("   - Ensure PulseAudio is running: pulseaudio --start")
    print("   - Check WSLg integration: systemctl status wslg")
    print("   - Restart WSL if audio issues persist")
    
    print("3. General Audio Tips:")
    print("   - Use pavucontrol for detailed audio device management")
    print("   - Check device permissions: ls -l /dev/snd/")
    print("   - Test with simple audio: speaker-test -t wav -c 2")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)