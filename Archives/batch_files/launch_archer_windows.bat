@echo off
REM ARCHER Windows Launcher (equivalent to launch_archer.sh)
REM This script launches ARCHER on Windows

echo ========================================
echo  Launching ARCHER on Windows
echo ========================================
echo.

REM Change to project directory (adjust path as needed)
cd /d D:\ARCHER_SWARM

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found at venv\Scripts\activate.bat
    echo Please run setup_windows.bat first.
    pause
    exit /b 1
)

REM Set PYTHONPATH (adjust path as needed)
set PYTHONPATH=D:\ARCHER_SWARM\venv\Lib\site-packages;%PYTHONPATH%

echo Virtual environment activated.
echo PYTHONPATH set to: %PYTHONPATH%
echo.

REM Launch ARCHER
echo Starting ARCHER...
echo Press Ctrl+C to stop
echo.

python -c "import src.compatibility; import src.main"

echo.
echo ARCHER stopped.
pause