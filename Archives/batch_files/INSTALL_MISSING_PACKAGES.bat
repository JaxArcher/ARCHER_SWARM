@echo off
REM ARCHER Missing Packages Installer
REM Installs required Python packages for full functionality

echo ========================================
echo  ARCHER Missing Packages Installer
 echo ========================================
echo.

REM Navigate to ARCHER directory
cd /d D:\ARCHER_SWARM

echo Installing missing packages...
echo.

REM Install requests
.venv-windows\Scripts\python.exe -m pip install requests
echo ✅ requests installed

REM Install aiohttp
.venv-windows\Scripts\python.exe -m pip install aiohttp
echo ✅ aiohttp installed

REM Install soundfile (for audio)
.venv-windows\Scripts\python.exe -m pip install soundfile
echo ✅ soundfile installed

REM Install numpy (for numerical operations)
.venv-windows\Scripts\python.exe -m pip install numpy
echo ✅ numpy installed

echo.
echo 🎉 All packages installed successfully!
echo.
echo You can now run:
echo   python FIX_422_ERROR.py
echo   python gui_main.py

pause