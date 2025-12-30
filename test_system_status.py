#!/usr/bin/env python3
"""
Simple system status checker for ARCHER post-reboot verification
"""

import sys
import os
import platform
import subprocess

def check_python_environment():
    """Check Python environment and basic functionality"""
    print("=== PYTHON ENVIRONMENT CHECK ===")
    print(f"Python version: {sys.version}")
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Current directory: {os.getcwd()}")
    print(f"ARCHER directory exists: {os.path.exists('src/main.py')}")
    print()

def check_usb_devices():
    """Check USB devices using system commands"""
    print("=== USB DEVICES CHECK ===")
    
    try:
        # Try Windows-style USB check
        if platform.system() == 'Windows':
            result = subprocess.run(['powershell', 'Get-PnpDevice', '-Class', 'USB'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                usb_devices = [line for line in result.stdout.split('\n') if 'USB' in line]
                print(f"Found {len(usb_devices)} USB devices")
                for device in usb_devices[:5]:  # Show first 5
                    print(f"  - {device.strip()}")
            else:
                print("⚠️ Could not check USB devices via PowerShell")
        else:
            # Try Linux-style USB check
            result = subprocess.run(['lsusb'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                usb_devices = result.stdout.strip().split('\n')
                print(f"Found {len(usb_devices)} USB devices")
                for device in usb_devices[:5]:  # Show first 5
                    print(f"  - {device.strip()}")
            else:
                print("⚠️ Could not check USB devices via lsusb")
                
    except Exception as e:
        print(f"⚠️ USB check failed: {e}")
    
    print()

def check_webcam():
    """Check webcam availability"""
    print("=== WEBCAM CHECK ===")
    
    try:
        # Try to import OpenCV
        try:
            import cv2
            print("[OK] OpenCV available")
            
            # Try to access camera
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                print("[OK] Webcam detected and accessible")
                # Get camera properties
                width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
                height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
                fps = cap.get(cv2.CAP_PROP_FPS)
                print(f"  Resolution: {width}x{height}")
                print(f"  FPS: {fps}")
                cap.release()
            else:
                print("[WARN] Webcam not accessible (may not be connected)")
        except ImportError:
            print("[WARN] OpenCV not available - cannot check webcam")
            
    except Exception as e:
        print(f"[WARN] Webcam check failed: {e}")
    
    print()

def check_archer_core():
    """Check ARCHER core functionality"""
    print("=== ARCHER CORE CHECK ===")
    
    # Check if main file exists
    if os.path.exists('src/main.py'):
        print("[OK] ARCHER main.py found")
    else:
        print("[ERROR] ARCHER main.py not found")
        return
    
    # Try to import core modules
    core_modules = [
        'src.events.bus',
        'src.memory.semantic_memory',
        'src.llm.router',
        'src.agents.assistant'
    ]
    
    for module in core_modules:
        try:
            # Convert path to module name
            module_name = module.replace('/', '.').replace('\\', '.')
            __import__(module_name)
            print(f"[OK] {module} imported successfully")
        except ImportError as e:
            print(f"[WARN] {module} import failed: {e}")
        except Exception as e:
            print(f"[WARN] {module} error: {e}")
    
    print()

def check_optional_features():
    """Check optional features"""
    print("=== OPTIONAL FEATURES CHECK ===")
    
    optional_modules = [
        ('Voice Pipeline', 'src.voice.voice_pipeline'),
        ('Vision System', 'src.vision.observer'),
        ('TTS System', 'src.voice.tts'),
        ('STT System', 'src.voice.stt')
    ]
    
    for name, module in optional_modules:
        try:
            __import__(module.replace('/', '.').replace('\\', '.'))
            print(f"[OK] {name} available")
        except ImportError:
            print(f"[WARN] {name} not available (optional)")
        except Exception as e:
            print(f"[WARN] {name} error: {e}")
    
    print()

def main():
    """Run all system checks"""
    print("ARCHER POST-REBOOT SYSTEM STATUS CHECK")
    print("=" * 50)
    print()
    
    try:
        check_python_environment()
        check_usb_devices()
        check_webcam()
        check_archer_core()
        check_optional_features()
        
        print("=== SUMMARY ===")
        print("System check completed. Review results above.")
        print("[OK] Basic functionality should work")
        print("[WARN] Optional features may need additional setup")
        
    except Exception as e:
        print(f"[ERROR] System check failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())