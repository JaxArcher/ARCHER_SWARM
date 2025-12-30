@echo off
REM ARCHER Windows Setup Script
REM This script sets up ARCHER on native Windows

echo ========================================
echo  ARCHER Windows Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.12+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Python found. Version:
python --version
echo.

REM Check Python version (must be 3.12+)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo %PYTHON_VERSION% | findstr /r "3\.[1-9][0-9]*\." >nul
if errorlevel 1 (
    echo ERROR: Python 3.12+ required. Current version: %PYTHON_VERSION%
    pause
    exit /b 1
)

echo Python version check passed.
echo.

REM Create virtual environment if it doesn't exist
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
) else (
    echo Virtual environment already exists.
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing requirements...
pip install -r requirements_windows.txt

if errorlevel 1 (
    echo.
    echo WARNING: Some dependencies failed to install.
    echo This is normal - ARCHER gracefully handles missing optional dependencies.
    echo.
)

echo.
echo Setup complete!
echo.
echo To run ARCHER:
echo   1. Double-click 'run_archer_windows.bat'
echo   2. Or run: venv\Scripts\activate.bat && python src\main.py
echo.
echo For GUI mode: python archer_desktop_gui.py
echo.

pause