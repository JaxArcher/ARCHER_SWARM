@echo off
echo Starting ARCHER GUI (restored working version)...
cd /d "D:\ARCHER_SWARM"
set GRADIO_SERVER_PORT=7860
python archer_gui.py
if errorlevel 1 (
    echo Python failed, trying py...
    py archer_gui.py
)
pause