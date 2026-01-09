@echo off
REM ARCHER Windows Launcher
REM This script runs ARCHER on Windows

echo ========================================
echo  Starting ARCHER on Windows
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo ERROR: Virtual environment not found.
    echo Please run setup_windows.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo Virtual environment activated.
echo.

REM Set environment variables
set ENABLE_VISION=true
set PYTHONPATH=%CD%\src;%PYTHONPATH%

echo Starting ARCHER...
echo Press Ctrl+C to stop
echo.

python src\main.py

echo.
echo ARCHER stopped.
pause