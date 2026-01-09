@echo off
cd /d "D:\ARCHER_SWARM"

echo ARCHER AI Assistant - Enhanced Launch
echo ====================================

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Apply compatibility fixes
echo Applying compatibility fixes...
python -c "import src.compatibility; print('Compatibility fixes applied')"
if errorlevel 1 (
    echo Error: Failed to apply compatibility fixes
    pause
    exit /b 1
)

REM Test GUI availability
echo Testing GUI components...
python -c "from PyQt6.QtWidgets import QApplication; print('GUI ready')"
if errorlevel 1 (
    echo Error: GUI components not available
    echo Installing PyQt6...
    venv\Scripts\pip.exe install PyQt6
    if errorlevel 1 (
        echo Failed to install PyQt6
        pause
        exit /b 1
    )
)

REM Launch ARCHER with proper error handling
echo Launching ARCHER core system...
python -c "import src.compatibility; import src.main; src.main.main()"
if errorlevel 1 (
    echo Error: ARCHER failed to launch
    echo Check logs/archer.log for details
    pause
    exit /b 1
)

echo.
echo ARCHER is running with both voice and GUI interfaces
echo Look for the ARCHER window on your desktop
echo.
=======
REM Launch ARCHER with proper error handling
echo Launching ARCHER core system...
python -c "import src.compatibility; import src.main; src.main.main()"
if errorlevel 1 (
    echo Error: ARCHER failed to launch
    echo Check logs/archer.log for details
    pause
    exit /b 1
)

echo.
echo ARCHER is running with both voice and GUI interfaces
echo Look for the ARCHER window on your desktop
echo.

echo ARCHER shutdown complete
pause