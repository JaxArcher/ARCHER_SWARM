# ARCHER Windows Conversion Plan

## 🎯 **Objective**: Convert from WSL-mixed to pure Windows project

## 📋 **Current Architecture (Problems)**
- ❌ WSL dependencies for Python paths
- ❌ Audio playback issues (WSL→Windows)
- ❌ Mixed path confusion (/mnt/d/ vs D:\\)
- ❌ Complex startup process
- ❌ Docker dependencies for simple functionality

## ✅ **Target Architecture (Pure Windows)**
- ✅ Native Windows Python installation
- ✅ Direct Windows audio playback
- ✅ Simple .bat file startup
- ✅ Standard Windows file paths
- ✅ Optional Docker (not required for core)

## 🔄 **Conversion Steps**

### Step 1: Preserve Working Components
```bash
# Backup current working F5-TTS implementation
mkdir -p windows_migration
cp -r src/voice/tts.py windows_migration/tts_fixed.py
cp -r venv_f5tts windows_migration/
cp archer_gui.py windows_migration/
cp -r assets windows_migration/
```

### Step 2: Create Windows Project Structure
```
ARCHER_WINDOWS/
├── src/
│   └── voice/
│       ├── tts.py (Windows-compatible)
│       └── platform_utils.py (Windows audio)
├── venv_f5tts/ (copy from WSL)
├── archer_gui.py (Windows launcher)
├── archer_gui.bat (one-click launcher)
├── assets/ (voice files, models)
├── logs/
├── config/
└── README_WINDOWS.md
```

### Step 3: Windows-Specific Changes
```python
# Update paths in tts.py
self.config.index_tts_path = Path("D:/ARCHER_WINDOWS/index-tts")  # Windows path
ref_audio_path = "assets/examples/basic/basic_ref_en.wav"  # Local audio

# Update platform_utils.py for Windows audio
def play_audio_file(file_path: str) -> bool:
    """Windows audio playback using winsound or pygame."""
    try:
        import winsound
        winsound.PlaySound(file_path, winsound.SND_FILENAME)
        return True
    except ImportError:
        try:
            import pygame
            pygame.mixer.init()
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            return True
        except ImportError:
            logger.error("No audio backend available")
            return False
```

### Step 4: Windows Launcher
```batch
@echo off
cd /d "D:\ARCHER_WINDOWS"
call venv_f5tts\Scripts\activate.bat
set PYTHONPATH="D:\ARCHER_WINDOWS\src;D:\ARCHER_WINDOWS\venv_f5tts\lib\site-packages"
echo 🚀 Starting ARCHER GUI for Windows...
python archer_gui.py
pause
```

## 🚀 **Implementation Priority**

### Phase 1: Core Migration (1-2 hours)
1. Create `ARCHER_WINDOWS/` directory structure
2. Copy and adapt working F5-TTS code
3. Fix Windows audio playback
4. Test Windows F5-TTS functionality

### Phase 2: GUI & Integration (1-2 hours)  
1. Fix Windows path handling
2. Update F5-TTS reference audio paths
3. Test complete GUI functionality
4. Create Windows installer/service

### Phase 3: Deployment & Documentation (1 hour)
1. Create Windows setup script
2. Update documentation
3. Create Windows service option
4. Final testing

## 💡 **Key Advantages**

✅ **No WSL Complexity**: Direct Windows operation
✅ **Better Audio**: Native Windows audio drivers
✅ **Simpler Startup**: One .bat click
✅ **Better Performance**: No virtualization overhead
✅ **Easier Debugging**: Windows-native tools
✅ **Production Ready**: Standard Windows deployment

## 🎯 **Deliverables**

1. **`ARCHER_WINDOWS/`** - Complete Windows project
2. **`archer_gui.bat`** - One-click launcher
3. **`setup_windows.bat`** - Automated setup script
4. **`README_WINDOWS.md`** - Windows-specific docs
5. **Working F5-TTS** - Fully functional Windows audio

## ⚠️ **Minimal Breaking Changes**

- **File Paths**: Use Windows paths only
- **Audio**: Use Windows audio APIs
- **Python**: Use Windows Python (not WSL)
- **Startup**: Use Windows batch files
- **Dependencies**: Keep F5-TTS, add Windows audio libs

## 🔧 **Technical Notes**

### F5-TTS Compatibility
- ✅ Works identically in Windows
- ✅ Same model files and APIs
- ✅ Better GPU access (direct Windows CUDA)
- ✅ No audio forwarding issues

### Docker (Optional)
- Keep Docker compose for optional services
- Use Docker Desktop for Windows
- Core TTS works without Docker

## 🚀 **Ready for Chat-like Operation**

Once converted to Windows:
- ✅ Click `archer_gui.bat` → GUI opens
- ✅ Type text → F5-TTS generates speech  
- ✅ Hear audio immediately via Windows audio
- ✅ No WSL complications or path issues
- ✅ Chat-ready interface

**Result**: ARCHER becomes a true Windows desktop application with F5-TTS voice synthesis, just like a modern chat application! 🎉