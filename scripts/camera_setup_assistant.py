#!/usr/bin/env python3
"""
ARCHER Camera Setup Assistant

Helps diagnose camera issues and configure ARCHER for different camera types.
"""

import os
import sys
import cv2
import platform
import subprocess
from pathlib import Path
from typing import Optional, Tuple


def print_header():
    """Print the assistant header."""
    print("=" * 70)
    print("🎥 ARCHER Camera Setup Assistant")
    print("=" * 70)
    print()


def check_os():
    """Check operating system."""
    system = platform.system()
    print(f"📋 Operating System: {system}")
    
    if system == "Windows":
        print("   Note: WSL has limited USB access. Consider network camera solutions.")
    elif system == "Linux":
        print("   Note: Check USB permissions and kernel modules.")
    else:
        print(f"   Note: {system} support may be limited.")
    
    return system


def test_local_camera():
    """Test local USB camera."""
    print("\n🔍 Testing Local USB Camera...")
    
    try:
        # Test camera indices 0-3
        for i in range(4):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"   ✅ Camera found at index {i}")
                    print(f"      Resolution: {frame.shape[1]}x{frame.shape[0]}")
                    print(f"      Frame rate: {cap.get(cv2.CAP_PROP_FPS):.1f} FPS")
                    cap.release()
                    return i
                cap.release()
        
        print("   ❌ No local cameras found")
        return None
        
    except Exception as e:
        print(f"   ❌ Error testing local camera: {e}")
        return None


def test_network_camera(url: str):
    """Test network camera connection."""
    print(f"\n🌐 Testing Network Camera: {url}")
    
    try:
        cap = cv2.VideoCapture(url)
        if cap.isOpened():
            # Try to get a frame
            ret, frame = cap.read()
            if ret and frame is not None:
                print(f"   ✅ Network camera working!")
                print(f"      Resolution: {frame.shape[1]}x{frame.shape[0]}")
                print(f"      Frame rate: {cap.get(cv2.CAP_PROP_FPS):.1f} FPS")
                cap.release()
                return True
            else:
                print("   ⚠️  Camera connected but no frames received")
                cap.release()
                return False
        else:
            print("   ❌ Failed to connect to network camera")
            return False
            
    except Exception as e:
        print(f"   ❌ Network camera error: {e}")
        return False


def check_usb_devices():
    """Check USB devices (Linux only)."""
    if platform.system() != "Linux":
        return
        
    print("\n🔌 Checking USB Devices...")
    
    try:
        result = subprocess.run(["lsusb"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            camera_devices = [line for line in lines if 'camera' in line.lower() or 'webcam' in line.lower()]
            
            if camera_devices:
                print("   ✅ USB camera devices found:")
                for device in camera_devices:
                    print(f"      {device}")
            else:
                print("   ⚠️  No USB camera devices found")
                print("   All USB devices:")
                for line in lines[:5]:  # Show first 5 devices
                    print(f"      {line}")
        else:
            print("   ❌ lsusb command failed")
            
    except Exception as e:
        print(f"   ❌ Error checking USB devices: {e}")


def check_video_devices():
    """Check video devices (Linux only)."""
    if platform.system() != "Linux":
        return
        
    print("\n📹 Checking Video Devices...")
    
    video_dir = Path("/dev")
    video_devices = list(video_dir.glob("video*"))
    
    if video_devices:
        print(f"   ✅ Found {len(video_devices)} video device(s):")
        for device in video_devices:
            print(f"      {device}")
    else:
        print("   ❌ No video devices found")


def suggest_solutions(local_found: bool, network_test: Optional[bool] = None):
    """Suggest solutions based on test results."""
    print("\n💡 Recommended Solutions:")
    
    if local_found:
        print("   ✅ Local camera working! Configure ARCHER with:")
        print("      ENABLE_VISION=true")
        print("      # No CAMERA_URL needed for local camera")
        print()
        print("   To use this camera, ARCHER will automatically detect it.")
        
    else:
        print("   ❌ Local camera not found. Try these solutions:")
        print()
        print("   1. 📱 SMARTPHONE CAMERA (Easiest):")
        print("      • Install 'IP Webcam' app on Android")
        print("      • Start server and note the URL")
        print("      • Configure ARCHER:")
        print("        CAMERA_URL='http://phone-ip:8080/video'")
        print("        ENABLE_VISION=true")
        print()
        
        print("   2. 🖥️ VIRTUAL CAMERA (Windows):")
        print("      • Install OBS Studio")
        print("      • Add your webcam as source")
        print("      • Use OBS Virtual Camera plugin")
        print("      • Configure ARCHER to use OBS stream")
        print()
        
        print("   3. 🛒 DEDICATED IP CAMERA:")
        print("      • Purchase affordable IP camera (Wyze Cam v3)")
        print("      • Set up on your network")
        print("      • Configure ARCHER with RTSP URL")
        print()
        
        print("   4. 🚫 DISABLE VISION (Temporary):")
        print("      • Set ENABLE_VISION=false")
        print("      • Use ARCHER without vision features")
        print("      • All other functionality remains available")


def configure_archer(camera_type: str, camera_url: Optional[str] = None):
    """Configure ARCHER for the selected camera type."""
    print(f"\n🛠️ Configuring ARCHER for {camera_type}...")
    
    env_file = Path(".env")
    
    if not env_file.exists():
        print("   Creating .env file...")
        with open(env_file, "w") as f:
            f.write("# ARCHER Configuration\n")
    
    # Read current config
    with open(env_file, "r") as f:
        lines = f.readlines()
    
    # Update or add camera settings
    updated_lines = []
    camera_config_added = False
    
    for line in lines:
        if line.strip().startswith("ENABLE_VISION="):
            if camera_type == "none":
                updated_lines.append("ENABLE_VISION=false\n")
            else:
                updated_lines.append("ENABLE_VISION=true\n")
            camera_config_added = True
        elif line.strip().startswith("CAMERA_URL="):
            if camera_url:
                updated_lines.append(f"CAMERA_URL=\"{camera_url}\"\n")
            # else keep existing or remove
            camera_config_added = True
        else:
            updated_lines.append(line)
    
    # Add missing configurations
    if not camera_config_added:
        if camera_type == "none":
            updated_lines.append("\n# Camera Configuration\n")
            updated_lines.append("ENABLE_VISION=false\n")
        else:
            updated_lines.append("\n# Camera Configuration\n")
            updated_lines.append("ENABLE_VISION=true\n")
            if camera_url:
                updated_lines.append(f"CAMERA_URL=\"{camera_url}\"\n")
    
    # Write updated config
    with open(env_file, "w") as f:
        f.writelines(updated_lines)
    
    print(f"   ✅ ARCHER configured for {camera_type}")
    print(f"   Updated .env file: {env_file}")
    
    # Show current camera settings
    print("\n📋 Current Camera Settings:")
    with open(env_file, "r") as f:
        for line in f:
            if "ENABLE_VISION" in line or "CAMERA_URL" in line:
                print(f"   {line.strip()}")


def main():
    """Main assistant workflow."""
    print_header()
    
    # Check operating system
    os_type = check_os()
    
    # Check USB and video devices
    if os_type == "Linux":
        check_usb_devices()
        check_video_devices()
    
    # Test local camera
    local_camera_index = test_local_camera()
    
    # Test network camera (common smartphone URL)
    smartphone_url = "http://192.168.1.105:8080/video"
    network_working = test_network_camera(smartphone_url) if not local_camera_index else None
    
    # Suggest solutions
    suggest_solutions(local_camera_index is not None, network_working)
    
    # Interactive configuration
    print("\n🎛️ Camera Configuration Menu:")
    print("   1. Use local USB camera (if detected)")
    print("   2. Use smartphone as network camera")
    print("   3. Use IP camera (enter URL)")
    print("   4. Disable vision temporarily")
    print("   5. Exit without changes")
    
    choice = input("\n📝 Enter your choice (1-5): ")
    
    if choice == "1":
        if local_camera_index is not None:
            configure_archer("local")
        else:
            print("   ❌ No local camera detected. Cannot configure.")
            
    elif choice == "2":
        print("\n📱 Smartphone Camera Setup:")
        print("   1. Install 'IP Webcam' app on your Android phone")
        print("   2. Start the server in the app")
        print("   3. Note the URL shown in the app")
        print()
        
        phone_url = input("   Enter your phone's camera URL (e.g., http://192.168.1.105:8080/video): ")
        
        if phone_url:
            configure_archer("smartphone", phone_url)
            print(f"\n   🎉 ARCHER is now configured to use your smartphone camera!")
            print(f"   Make sure your phone is connected to the same WiFi network.")
        else:
            print("   ❌ No URL provided. Configuration cancelled.")
            
    elif choice == "3":
        print("\n🌐 IP Camera Setup:")
        print("   Enter the RTSP or HTTP URL of your IP camera")
        print("   Examples:")
        print("   • rtsp://username:password@192.168.1.100:554/stream1")
        print("   • http://192.168.1.101:8080/video.mjpeg")
        print()
        
        ip_url = input("   Enter your IP camera URL: ")
        
        if ip_url:
            configure_archer("ip_camera", ip_url)
            print(f"\n   🎉 ARCHER is now configured to use your IP camera!")
        else:
            print("   ❌ No URL provided. Configuration cancelled.")
            
    elif choice == "4":
        configure_archer("none")
        print("\n   ⚠️  Vision features disabled.")
        print("   ARCHER will work without camera input.")
        print("   You can enable vision later when you have a working camera.")
        
    elif choice == "5":
        print("\n   👋 Exiting without changes.")
        print("   You can run this assistant again later.")
    
    else:
        print(f"\n   ❌ Invalid choice: {choice}")
    
    print("\n" + "=" * 70)
    print("🎥 Camera Setup Assistant Complete")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Camera setup assistant interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        print("Please try running the assistant again.")
        sys.exit(1)