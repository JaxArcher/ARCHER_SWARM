@echo off
REM ARCHER Hybrid Launch Script
REM Backend + TTS in containers, GUI on host with TTS support

echo =========================================
echo   Launching ARCHER (Hybrid Mode)
echo   Backend + TTS: Containers
echo   Desktop GUI: Host (with TTS)
echo =========================================
echo.

REM Check if Docker is running
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker not found or not running. Please install/start Docker Desktop.
    pause
    exit /b 1
)

echo Starting containerized services...
docker-compose -f docker-compose.working.yml up -d ollama chroma archer-backend

REM Start TTS container (ensure it's running on port 5501)
docker start chatterbox >nul 2>&1
if errorlevel 1 (
    echo Creating new Chatterbox TTS container...
    docker run -d --name chatterbox -p 5501:5500 --gpus all chatterbox-tts:latest
)

echo Waiting for services to initialize...
timeout /t 20 /nobreak >nul

REM Check service status
docker ps --filter "name=archer-ollama" --format "{{.Names}}" | findstr "archer-ollama" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Ollama: Running (port 11434)
) else (
    echo ✗ Ollama: Not running
)

docker ps --filter "name=archer-chroma" --format "{{.Names}}" | findstr "archer-chroma" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ ChromaDB: Running (port 8001)
) else (
    echo ✗ ChromaDB: Not running
)

docker ps --filter "name=archer-backend" --format "{{.Names}}" | findstr "archer-backend" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Backend: Running (port 8000)
) else (
    echo ✗ Backend: Not running
)

docker ps --filter "name=chatterbox" --format "{{.Names}}" | findstr "chatterbox" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ TTS (Chatterbox): Running
) else (
    echo ✗ TTS (Chatterbox): Not running
)

echo.
echo Setting up host environment for GUI...

REM Set environment variables for host GUI
set PYTHONPATH=%~dp0
set OLLAMA_HOST=localhost:11434
set CHROMA_HOST=localhost:8001
set BACKEND_HOST=localhost:8000
set CHATTERBOX_HOST=localhost:5501
set ENABLE_GUI=true
set ENABLE_VISION=false
set ENABLE_TTS=true

echo Environment variables set:
echo • PYTHONPATH: %PYTHONPATH%
echo • OLLAMA_HOST: %OLLAMA_HOST%
echo • CHROMA_HOST: %CHROMA_HOST%
echo • BACKEND_HOST: %BACKEND_HOST%

echo.
echo Starting ARCHER Desktop GUI on host...

REM Check if virtual environment exists and activate
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo Warning: Virtual environment not found. Using system Python.
)

REM Start the desktop GUI
echo Launching archer_desktop_gui.py...
python archer_desktop_gui.py

echo.
echo To stop ARCHER services: docker-compose -f docker-compose.working.yml down
pause