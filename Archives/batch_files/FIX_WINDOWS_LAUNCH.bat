@echo off
REM ARCHER Windows Launch Fix
REM Fixes directory issues and installs missing dependencies

echo ========================================
echo  ARCHER Windows Launch Fix
 echo ========================================
echo.

REM Navigate to the correct directory
cd /d D:\ARCHER_SWARM

echo Current directory: %cd%
echo.

REM Check if we're in the right place
if not exist "gui_main.py" (
    echo ERROR: Not in ARCHER_SWARM directory!
    echo Expected to find gui_main.py
    pause
    exit /b 1
)

echo ✅ Found ARCHER project files
echo.

REM Install additional required packages
.venv-windows\Scripts\python.exe -m pip install --upgrade pip
.venv-windows\Scripts\python.exe -m pip install opencv-python sounddevice

echo ✅ Installed additional dependencies
echo.

REM Launch ARCHER
.venv-windows\Scripts\python.exe gui_main.py

pause