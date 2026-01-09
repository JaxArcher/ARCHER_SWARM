@echo off
REM ARCHER Complete Setup
REM Creates virtual environment and installs all packages

echo ========================================
echo  ARCHER Complete Setup
 echo ========================================
echo.

REM Navigate to ARCHER directory
cd /d D:\ARCHER_SWARM

echo Checking Python installation...
where python
if %ERRORLEVEL% neq 0 (
    echo ❌ Python not found in PATH
    echo Please install Python first from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Create virtual environment
python -m venv .venv-windows
if %ERRORLEVEL% neq 0 (
    echo ❌ Failed to create virtual environment
    pause
    exit /b 1
)

echo ✅ Virtual environment created
echo.

REM Activate and install packages
call .venv-windows\Scripts\activate.bat

if %ERRORLEVEL% neq 0 (
    echo ❌ Failed to activate virtual environment
    pause
    exit /b 1
)

echo ✅ Virtual environment activated
echo.

echo Installing required packages...
pip install --upgrade pip
pip install requests aiohttp soundfile numpy PyQt6

if %ERRORLEVEL% neq 0 (
    echo ❌ Failed to install packages
    pause
    exit /b 1
)

echo ✅ All packages installed
echo.

echo Testing package imports...
python -c "import requests, aiohttp, soundfile, numpy, PyQt6; print('✅ All packages work!')"

if %ERRORLEVEL% neq 0 (
    echo ❌ Package import test failed
    pause
    exit /b 1
)

echo ✅ Package test passed
echo.

echo 🎉 ARCHER setup complete!
echo.
echo You can now run:
echo   python FIX_422_ERROR.py
echo   python gui_main.py
echo.

pause