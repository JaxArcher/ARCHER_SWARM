# WSL Webcam Setup Instructions

## Problem
ARCHER running in WSL cannot access the Windows webcam directly. The camera appears as `/dev/video*` devices in Linux but requires USB device sharing from Windows.

## Solution: Use usbipd-win

### Step 1: Install usbipd-win on Windows
```powershell
# Run PowerShell as Administrator
winget install usbipd
# OR download from: https://github.com/dorssel/usbipd-win/releases
```

### Step 2: List Available USB Devices
```powershell
# In Windows PowerShell (Admin)
usbipd list
```
Look for your webcam (usually shows as "Integrated Camera" or similar).

### Step 3: Bind the Webcam to usbipd
```powershell
# Replace X with your camera's BUSID from the list command
usbipd bind --busid X-X
```

### Step 4: Attach to WSL
```powershell
# From Windows PowerShell (Admin)
usbipd attach --wsl --busid X-X
```

### Step 5: Verify in WSL
```bash
cd /mnt/d/ARCHER_SWARM
ls /dev/video*
# Should now show /dev/video0 or similar
```

### Step 6: Test Camera Access
```bash
cd /mnt/d/ARCHER_SWARM
source venv/bin/activate
python scripts/test_vision.py
```

## Troubleshooting

### If usbipd attach fails:
- Close any camera-using apps in Windows
- Try `usbipd detach --busid X-X` first
- Restart WSL: `wsl --shutdown` then `wsl`

### If camera still not detected:
- Check device permissions: `sudo chmod 666 /dev/video0`
- Verify WSL version: `wsl --version` (should be WSL 2)

### Alternative: Use Windows Camera App
For testing, you can run ARCHER on native Windows instead of WSL for full camera access.

## Current Status
- **Vision System**: Code is ready but hardware inaccessible in WSL
- **Fallback**: System gracefully handles missing camera (continues in text mode)
- **Recommendation**: Use usbipd for WSL camera access, or deploy to native Windows for full features</content>
<parameter name="filePath">WEBCAM_SETUP_WSL.md