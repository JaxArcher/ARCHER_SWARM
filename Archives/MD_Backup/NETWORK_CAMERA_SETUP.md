# ARCHER Network Camera Setup Guide

**Updated: November 2025**

This guide explains how to configure ARCHER to use a network camera instead of a local webcam, which resolves compatibility issues with local webcam drivers.

## 🎯 Why Use Network Camera?

Using a network camera provides several advantages:

1. **Compatibility**: Avoids local webcam driver conflicts
2. **Flexibility**: Use high-quality IP cameras
3. **Positioning**: Place camera anywhere on your network
4. **Performance**: Dedicated camera hardware
5. **Multiple Views**: Support for multiple cameras

## 📋 Supported Camera Types

ARCHER supports the following network camera protocols:

- **RTSP** (Real Time Streaming Protocol) - Most common for IP cameras
- **HTTP** (MJPEG/H264 streams) - Web-based camera streams
- **ONVIF** (via RTSP) - Standard IP camera protocol
- **MJPEG** - Simple web camera streams

## 🔧 Setup Instructions

### Step 1: Configure Your Network Camera

1. **Connect your IP camera** to your local network
2. **Find the camera's IP address** (check your router or camera documentation)
3. **Note the camera URL format** (see examples below)

### Step 2: Update ARCHER Configuration

Edit your `.env` file and add:

```env
# Use network camera instead of local webcam
ENABLE_VISION=true
CAMERA_URL="rtsp://username:password@192.168.1.100:554/stream1"
```

### Step 3: Common Camera URL Formats

Here are examples for popular camera brands:

#### **Generic RTSP**
```
rtsp://username:password@192.168.1.100:554/stream1
```

#### **ONVIF Standard**
```
rtsp://admin:password@192.168.1.101:554/cam/realmonitor?channel=1&subtype=0
```

#### **HTTP MJPEG**
```
http://192.168.1.102:8080/video.mjpeg
```

#### **HTTP H264**
```
http://username:password@192.168.1.103:8080/video
```

#### **Axis Cameras**
```
http://root:password@192.168.1.104/axis-cgi/mjpg/video.cgi
```

#### **Dahua Cameras**
```
rtsp://admin:password@192.168.1.105:554/cam/realmonitor?channel=1&subtype=0
```

#### **Hikvision Cameras**
```
rtsp://admin:password@192.168.1.106:554/Streaming/Channels/101
```

### Step 4: Test the Connection

Run ARCHER and check the logs:

```bash
python src/main.py
```

Look for messages like:
```
✓ Successfully connected to network camera: rtsp://username:*****@192.168.1.100:554/stream1
✓ Camera properties - FPS: 30.0, Resolution: 1920x1080
```

### Step 5: Troubleshooting

#### **Connection Issues**
- Verify camera IP address
- Check network connectivity
- Test URL with VLC player first
- Ensure firewall allows the port

#### **Authentication Issues**
- Verify username and password
- Check for special characters in credentials
- Try URL-encoding special characters

#### **Performance Issues**
- Reduce resolution if needed
- Use lower FPS if bandwidth is limited
- Try different protocols (RTSP vs HTTP)

## 🎛️ Advanced Configuration

### Multiple Cameras

You can configure multiple cameras in your code:

```python
from src.vision.network_camera import NetworkCameraManager

# Create camera manager
camera_manager = NetworkCameraManager()

# Add multiple cameras
camera_manager.add_camera("main", "rtsp://user:pass@192.168.1.100/stream1")
camera_manager.add_camera("side", "rtsp://user:pass@192.168.1.101/stream1")

# Set active camera
camera_manager.set_active_camera("main")
```

### Camera Parameters

You can pass additional OpenCV parameters:

```python
camera = NetworkCamera(
    "rtsp://user:pass@192.168.1.100/stream1",
    buffer_size=8192,
    apiPreference=cv2.CAP_FFMPEG
)
```

## 🔐 Security Recommendations

1. **Use strong passwords** for your cameras
2. **Change default credentials** on all IP cameras
3. **Use separate VLAN** for cameras if possible
4. **Update camera firmware** regularly
5. **Disable UPnP** on cameras
6. **Use HTTPS** when available

## 📊 Performance Optimization

For best performance with network cameras:

- **Resolution**: 1280x720 is usually sufficient for ARCHER
- **FPS**: 15-30 FPS is ideal for vision analytics
- **Protocol**: RTSP is generally more efficient than HTTP
- **Bandwidth**: Ensure sufficient network bandwidth
- **Latency**: Use wired connections when possible

## 🎯 Recommended Camera Models

### Budget Options
- **Wyze Cam v3** - Affordable, RTSP capable
- **TP-Link Tapo C200** - Good quality, easy setup
- **Blink Mini** - Compact, reliable

### Mid-Range Options
- **Reolink RLC-510A** - 5MP, excellent night vision
- **Amcrest UltraHD** - 4K, ONVIF support
- **Axis M3046-V** - Professional grade

### High-End Options
- **Hikvision DS-2CD2347G1-LU** - 4MP, excellent low-light
- **Dahua IPC-HFW5442E-ZE** - 4K, AI features
- **Bosch MIC IP** - Industrial grade

## 🔄 Migration from Local Webcam

If you're switching from local webcam to network camera:

1. **Update `.env`** with your camera URL
2. **Disable local camera** in ARCHER settings
3. **Test connection** before full deployment
4. **Monitor performance** and adjust as needed

## 📚 Additional Resources

- [OpenCV VideoCapture Documentation](https://docs.opencv.org/4.x/d8/dfe/classcv_1_1VideoCapture.html)
- [RTSP Protocol Guide](https://en.wikipedia.org/wiki/Real_Time_Streaming_Protocol)
- [ONVIF Standard](https://www.onvif.org/)

## 🆘 Support

If you encounter issues with network camera setup:

1. **Check ARCHER logs** for detailed error messages
2. **Test camera URL** with VLC player first
3. **Verify network connectivity** to the camera
4. **Check camera documentation** for specific URL formats
5. **Contact camera manufacturer** for support

The network camera feature is designed to be robust with automatic reconnection and error handling, making it a reliable solution for ARCHER's vision capabilities.