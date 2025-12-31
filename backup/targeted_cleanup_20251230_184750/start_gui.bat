@echo off
cd /d "D:\ARCHER_SWARM"
echo Starting ARCHER GUI on port 7863...
set GRADIO_SERVER_PORT=7863
rem Try different Python installations
try (
    python archer_gui.py
) || (
    echo Python not found, trying py...
    py archer_gui.py
) || (
    echo Python not found, trying python3...
    python3 archer_gui.py
) || (
    echo ERROR: No Python installation found
    pause
)