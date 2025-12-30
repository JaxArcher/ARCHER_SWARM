# 🚨 Webcam Not Recognized - Complete Troubleshooting Guide

**Updated: November 2025**

This guide helps you resolve webcam recognition issues and provides alternative solutions for ARCHER.

## 🔍 **Step 1: Diagnose the Problem**

### **Check if Webcam is Physically Connected**
1. **Unplug and replug** the USB webcam
2. **Try different USB ports** (preferably USB 2.0 ports)
3. **Check USB cable** for damage
4. **Test on another computer** if possible

### **Check Windows Device Manager**
1. Press `Win + X` and select **Device Manager**
2. Look under **Cameras** or **Imaging devices**
3. Check for any yellow warning triangles ⚠️

### **Check Linux USB Devices**
```bash
# List all USB devices
lsusb

# Look for video devices
ls /dev/video*

# Check kernel messages for USB errors
dmesg | grep -i usb
dmesg | grep -i video
```

## 🛠️ **Step 2: Fix USB/Webcam Recognition**

### **Windows Solutions**

#### **Method 1: Update USB Drivers**
1. Open **Device Manager**
2. Expand **Universal Serial Bus controllers**
3. Right-click each **USB Root Hub** → **Update driver**
4. Select **Search automatically for updated driver software**

#### **Method 2: Uninstall and Reinstall Webcam**
1. Open **Device Manager**
2. Find your webcam under **Cameras** or **Imaging devices**
3. Right-click → **Uninstall device**
4. Check "Delete the driver software for this device"
5. Click **Uninstall**
6. **Restart computer** - Windows will reinstall drivers automatically

#### **Method 3: Update Webcam Drivers Manually**
1. Find your webcam model (check device or packaging)
2. Visit manufacturer's website (Logitech, Microsoft, etc.)
3. Download latest drivers for your model
4. Install drivers and restart

### **Linux Solutions**

#### **Method 1: Reset USB Subsystem**
```bash
# Unload and reload USB drivers
sudo modprobe -r uvcvideo
sudo modprobe uvcvideo

# Check if webcam appears
ls /dev/video*
```

#### **Method 2: Check USB Permissions**
```bash
# Add your user to video group
sudo usermod -aG video $USER

# Apply changes
newgrp video
```

#### **Method 3: Check Kernel Modules**
```bash
# Check if uvcvideo module is loaded
lsmod | grep uvcvideo

# Load module if missing
sudo modprobe uvcvideo
```

## 🌐 **Step 3: Alternative Solutions (No Webcam Needed)**

### **Option A: Use Your Smartphone as a Network Camera**

#### **Android (IP Webcam App)**
1. Install **IP Webcam** from Google Play
2. Open app and start server
3. Note the URL (usually `http://phone-ip:8080/video`)
4. Configure ARCHER:
   ```env
   CAMERA_URL="http://192.168.1.105:8080/video"
   ENABLE_VISION=true
   ```

#### **iPhone (Ephemeral App)**
1. Install **Ephemeral** or **iVCam** from App Store
2. Connect iPhone to same WiFi network
3. Note the RTSP URL provided by the app
4. Configure ARCHER:
   ```env
   CAMERA_URL="rtsp://192.168.1.106:554/stream"
   ENABLE_VISION=true
   ```

### **Option B: Use Existing IP Camera**

If you have any network-connected cameras:
- Security cameras
- Baby monitors
- Smart home cameras
- Game capture devices

Configure them as shown in `NETWORK_CAMERA_SETUP.md`.

### **Option C: Disable Vision Temporarily**

If you need ARCHER working immediately:
```env
ENABLE_VISION=false
```

This disables vision features but keeps all other functionality:
- ✅ Voice interaction
- ✅ LLM responses
- ✅ Memory system
- ✅ Proactive agents (without vision input)

## 🔄 **Step 4: WSL-Specific Solutions**

### **Problem: WSL Doesn't Access USB Devices Directly**

WSL (Windows Subsystem for Linux) has limited USB access. Here are solutions:

#### **Solution 1: Use Windows Camera via Network**
1. Install **OBS Studio** on Windows
2. Add your webcam as a video source
3. Set up **OBS Virtual Camera**
4. Use **OBS WebSocket** plugin
5. Configure ARCHER to connect to OBS virtual camera

#### **Solution 2: USB/IP (Advanced)**
```bash
# On Windows (requires USB/IP driver)
# On WSL:
sudo apt install linux-tools-generic
sudo modprobe usbip_core
sudo modprobe usbip_host
```

#### **Solution 3: Use Windows Host Camera**
1. Install **DroidCam** on Windows and Android
2. Connect phone via USB or WiFi
3. Use DroidCam as virtual webcam
4. Configure ARCHER to use network stream

## 🎯 **Step 5: Verify ARCHER Configuration**

### **Check Current Settings**
```bash
# Check your .env file
grep -i "camera\|vision" .env

# Check observer configuration
cat src/vision/observer.py | grep -A 5 -B 5 "CameraManager"
```

### **Test Camera Independently**
```python
# Test local camera
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("✅ Local camera working!")
    ret, frame = cap.read()
    if ret:
        print(f"✅ Frame captured: {frame.shape}")
    else:
        print("❌ Frame capture failed")
    cap.release()
else:
    print("❌ Local camera not available")

# Test network camera
from src.vision.network_camera import NetworkCamera
camera = NetworkCamera("http://192.168.1.100:8080/video")
if camera.connect():
    print("✅ Network camera working!")
else:
    print("❌ Network camera failed")
```

## 📋 **Step 6: Recommended Workflow**

### **Quick Fix (Get ARCHER Working Now)**
1. Disable vision temporarily: `ENABLE_VISION=false`
2. Use ARCHER in text mode
3. Focus on voice interaction first

### **Medium-Term Solution (Smartphone Camera)**
1. Install IP Webcam app on Android
2. Connect to same WiFi network
3. Configure ARCHER with phone camera URL
4. Enjoy full vision features

### **Long-Term Solution (Dedicated IP Camera)**
1. Purchase affordable IP camera (Wyze Cam v3 recommended)
2. Set up on your network
3. Configure ARCHER with RTSP stream
4. Get professional-quality vision input

## 🆘 **Emergency Recovery**

If your webcam is completely unresponsive:

### **Windows USB Reset**
1. Open **Device Manager**
2. Expand **Universal Serial Bus controllers**
3. Right-click each **USB Root Hub** → **Disable device**
4. Right-click each → **Enable device**
5. Restart computer

### **Linux USB Reset**
```bash
# Reset all USB devices
for i in /sys/bus/usb/devices/*; do
    echo 0 > $i/authorized
done

sleep 5

for i in /sys/bus/usb/devices/*; do
    echo 1 > $i/authorized
done
```

## 📚 **Additional Resources**

- **USB View (Windows)**: Download from Microsoft to diagnose USB issues
- **lsusb (Linux)**: `sudo apt install usbutils` for USB diagnostics
- **OBS Studio**: Free software for virtual camera setup
- **IP Webcam Apps**: Android/iOS apps for phone cameras

## 🎯 **Final Recommendation**

**Start with the smartphone solution** - it's the fastest way to get vision working:

1. **Install IP Webcam** on your Android phone
2. **Connect to WiFi**
3. **Start server** in the app
4. **Note the URL** (usually `http://phone-ip:8080/video`)
5. **Configure ARCHER**:
   ```env
   CAMERA_URL="http://192.168.1.105:8080/video"
   ENABLE_VISION=true
   ```
6. **Launch ARCHER** and enjoy full functionality!

This gives you immediate vision capabilities while you work on fixing the USB webcam issue.

**Remember**: The webcam recognition issue is likely a USB driver problem, not an ARCHER problem. Focus on fixing the USB subsystem first, then ARCHER will automatically detect the camera.