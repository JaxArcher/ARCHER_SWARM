# ARCHER Windows Deployment Guide

## Overview
This guide migrates ARCHER from WSL to native Windows for better hardware access (webcam, audio).

## Prerequisites
- **Windows 10/11** (64-bit)
- **Python 3.12+** from [python.org](https://python.org)
- **NVIDIA GPU** (optional, for faster AI processing)
- **Webcam** (built-in or external)

## Quick Start (5 minutes)

### Step 1: Copy Project to Windows
```cmd
# Copy entire ARCHER_SWARM folder to your Windows machine
# For example: C:\Users\YourName\ARCHER_SWARM
xcopy /E /I /H D:\ARCHER_SWARM C:\ARCHER_SWARM\
```

### Step 2: Run Setup
```cmd
cd C:\ARCHER_SWARM
setup_windows.bat
```

### Step 3: Launch ARCHER
```cmd
run_archer_windows.bat
```

## Detailed Setup

### Manual Installation
If the batch files don't work:

1. **Install Python 3.12+**
   - Download from https://python.org
   - Check "Add Python to PATH"

2. **Create Virtual Environment**
   ```cmd
   cd C:\ARCHER_SWARM
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```cmd
   pip install -r requirements_windows.txt
   ```

4. **Configure Environment**
   Create `.env` file:
   ```
   ENABLE_VISION=true
   # Add your API keys here
   ANTHROPIC_API_KEY=your_key_here
   GOOGLE_API_KEY=your_key_here
   ```

### Testing Components

1. **Test Vision (Webcam)**
   ```cmd
   venv\Scripts\activate
   python scripts\test_vision.py
   ```

2. **Test Voice**
   ```cmd
   venv\Scripts\activate
   python -c "from src.voice.tts import get_tts_manager; tts=get_tts_manager(); print('TTS ready')"
   ```

3. **Test GUI**
   ```cmd
   venv\Scripts\activate
   python archer_desktop_gui.py
   ```

## Expected Improvements

### ✅ **Fixed Issues**
- **Webcam Access**: Direct hardware access (no usbipd needed)
- **Audio Playback**: Native Windows audio support
- **Performance**: No WSL overhead
- **GUI**: Better Windows integration

### ⚠️ **Potential Issues**
- Some Linux-specific paths in logs (cosmetic only)
- PowerShell audio playback (works but different from Linux)

## Troubleshooting

### Webcam Not Detected
```cmd
# Check camera devices
python -c "import cv2; print([cv2.VideoCapture(i).isOpened() for i in range(5)])"
```

### Audio Issues
- Approved TTS engines work natively on Windows
- Check Windows audio settings
- Test with: `python -c "from src.voice.tts import get_tts_manager; tts=get_tts_manager(); print(f'TTS: {tts.current_engine.value}')"`

### Import Errors
- Run `pip install -r requirements_windows.txt` again
- Some optional dependencies may fail - this is normal

## File Structure (Windows)
```
C:\ARCHER_SWARM\
├── src\                    # Source code
├── scripts\               # Utility scripts
├── models\                # AI models
├── logs\                  # Log files
├── venv\                  # Virtual environment
├── setup_windows.bat      # Setup script
├── run_archer_windows.bat # Launcher
├── requirements_windows.txt # Windows dependencies
└── .env                   # Configuration
```

## Migration Complete ✅

ARCHER is now running natively on Windows with:
- ✅ Full webcam access
- ✅ Native audio support
- ✅ Better performance
- ✅ Windows GUI integration

The system maintains all functionality while gaining native hardware access.

**Note:** TTS requires approved engines (IndexTTS/Coqui/Bark/Kokoro) - pyttsx3 is not approved for ARCHER.