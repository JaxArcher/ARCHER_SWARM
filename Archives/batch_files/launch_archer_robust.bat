@echo off
cd /d "D:\ARCHER_SWARM"

echo ARCHER AI Assistant - Launching...
echo ====================================

REM Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo Error: Virtual environment not found!
    echo Please run: python -m venv venv
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Apply compatibility fixes and launch ARCHER
echo Applying compatibility fixes...
python -c "import src.compatibility; import torchaudio; print('Compatibility fixes applied successfully')"

if errorlevel 1 (
    echo Error: Failed to apply compatibility fixes
    pause
    exit /b 1
)

echo Launching ARCHER core system...
python -c "import src.compatibility; import src.main"

if errorlevel 1 (
    echo Error: ARCHER failed to launch
    echo Check logs/archer.log for details
    pause
    exit /b 1
)

echo ARCHER shutdown complete
pause