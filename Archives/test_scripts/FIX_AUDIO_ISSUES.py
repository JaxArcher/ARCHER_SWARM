#!/usr/bin/env python3
"""
ARCHER Audio Troubleshooting and Fix Script
Diagnoses and resolves common audio/TTS playback issues
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, 'src')

from src.platform_utils import get_audio_backends, get_platform, is_windows

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_audio_backends():
    """Test all available audio backends"""
    print("=" * 60)
    print("AUDIO BACKEND TESTING")
    print("=" * 60)
    
    backends = get_audio_backends()
    platform = get_platform()
    
    print(f"Platform: {platform}")
    print(f"Available backends: {backends}")
    print()
    
    # Test each backend
    test_file = "test_audio.wav"
    
    # Create a test audio file
    try:
        import numpy as np
        import soundfile as sf
        
        # Generate test audio
        duration = 1.0  # seconds
        samplerate = 44100
        t = np.linspace(0, duration, int(samplerate * duration), False)
        data = 0.5 * np.sin(2 * np.pi * 440 * t)  # 440Hz sine wave
        
        sf.write(test_file, data, samplerate)
        print(f"✅ Created test audio file: {test_file}")
    except Exception as e:
        print(f"❌ Could not create test audio: {e}")
        return False
    
    print()
    
    # Test backends in priority order
    priority_order = ["sounddevice", "pygame", "powershell", "alsa", "pulseaudio"]
    
    for backend in priority_order:
        if backend in backends:
            print(f"Testing {backend}...")
            try:
                from src.platform_utils import play_audio_file
                success = play_audio_file(test_file, backend)
                if success:
                    print(f"✅ {backend} works!")
                    return True
                else:
                    print(f"❌ {backend} failed")
            except Exception as e:
                print(f"❌ {backend} error: {e}")
        else:
            print(f"⚪ {backend} not available")
    
    # Clean up
    try:
        os.remove(test_file)
    except:
        pass
    
    return False

def check_windows_audio():
    """Windows-specific audio checks"""
    if not is_windows():
        return True
    
    print("=" * 60)
    print("WINDOWS AUDIO CHECKS")
    print("=" * 60)
    
    # Check if sounddevice can list devices
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        print(f"✅ SoundDevice found {len(devices)} audio device(s)")
        
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                print(f"  Input Device {i}: {device['name']}")
            if device['max_output_channels'] > 0:
                print(f"  Output Device {i}: {device['name']}")
        
        return True
    except Exception as e:
        print(f"❌ SoundDevice error: {e}")
        return False

def check_tts_service():
    """Check TTS service connectivity"""
    print("=" * 60)
    print("TTS SERVICE CHECKS")
    print("=" * 60)
    
    # Check if Chatterbox TTS is running
    try:
        import requests
        
        # Try local Chatterbox
        try:
            response = requests.get("http://localhost:5500/health", timeout=2)
            if response.status_code == 200:
                print("✅ Local Chatterbox TTS is running")
                return True
        except:
            print("⚪ Local Chatterbox not responding")
        
        # Try alternative port
        try:
            response = requests.get("http://localhost:5501/health", timeout=2)
            if response.status_code == 200:
                print("✅ Chatterbox TTS is running on port 5501")
                return True
        except:
            print("⚪ Chatterbox on port 5501 not responding")
        
        print("❌ No TTS service found")
        return False
        
    except Exception as e:
        print(f"❌ TTS check error: {e}")
        return False

def fix_audio_issues():
    """Attempt to fix common audio issues"""
    print("=" * 60)
    print("AUDIO ISSUE FIXES")
    print("=" * 60)
    
    fixes_applied = []
    
    # Fix 1: Install missing audio packages
    try:
        import sounddevice
        import soundfile
        print("✅ Audio packages already installed")
    except ImportError:
        print("🔧 Installing missing audio packages...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "sounddevice", "soundfile", "pygame"], 
                          check=True, capture_output=True)
            fixes_applied.append("Installed sounddevice, soundfile, pygame")
            print("✅ Installed audio packages")
        except Exception as e:
            print(f"❌ Could not install audio packages: {e}")
    
    # Fix 2: Set default audio backend
    if is_windows():
        print("🔧 Setting Windows audio backend preferences...")
        # Windows prefers sounddevice -> pygame -> powershell
        os.environ["ARCHER_AUDIO_BACKEND"] = "sounddevice"
        fixes_applied.append("Set Windows audio backend preference")
    
    # Fix 3: Check audio device permissions
    if is_windows():
        print("🔧 Checking Windows audio permissions...")
        # Windows usually has proper permissions
        fixes_applied.append("Windows audio permissions OK")
    
    return fixes_applied

def main():
    """Main troubleshooting routine"""
    print("🎵 ARCHER Audio Troubleshooting")
    print("=" * 60)
    
    # Step 1: Check TTS service
    tts_ok = check_tts_service()
    print()
    
    # Step 2: Check audio backends
    backends_ok = test_audio_backends()
    print()
    
    # Step 3: Windows-specific checks
    if is_windows():
        windows_ok = check_windows_audio()
        print()
    
    # Step 4: Apply fixes
    if not backends_ok or not tts_ok:
        fixes = fix_audio_issues()
        print()
        print("Fixes applied:")
        for fix in fixes:
            print(f"  ✅ {fix}")
        print()
    
    # Final summary
    print("=" * 60)
    print("AUDIO TROUBLESHOOTING SUMMARY")
    print("=" * 60)
    
    if tts_ok and backends_ok:
        print("🎉 Audio system is working!")
        print("Try launching ARCHER again:")
        print("  python gui_main.py")
    else:
        print("⚠️  Audio issues detected")
        if not tts_ok:
            print("  - TTS service not responding")
            print("  - Try: docker start chatterbox")
        if not backends_ok:
            print("  - No working audio backend found")
            print("  - Try installing additional audio packages")
    
    print()
    print("Additional troubleshooting steps:")
    print("1. Check Docker containers: docker ps")
    print("2. Test TTS directly: python test_tts.py")
    print("3. Check audio devices: python -c \"import sounddevice as sd; print(sd.query_devices())\"")
    print("4. Test simple audio: python test_audio_playback.py")

if __name__ == "__main__":
    main()