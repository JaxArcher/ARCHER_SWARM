@echo off
REM ARCHER Containerized Launch Script
REM This script launches ARCHER using Docker containers to avoid host dependency issues

echo =========================================
echo   Launching ARCHER (Containerized)
echo =========================================
echo.

REM Check if Docker is running
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker not found or not running. Please install/start Docker Desktop.
    pause
    exit /b 1
)

echo Starting Docker services...
docker-compose -f docker-compose.working.yml up -d

echo Waiting for services to initialize...
timeout /t 15 /nobreak >nul

REM Check service status
docker ps --filter "name=archer-ollama" --format "{{.Names}}" | findstr "archer-ollama" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Ollama: Running (port 11434)
) else (
    echo ✗ Ollama: Not running
)

docker ps --filter "name=archer-backend" --format "{{.Names}}" | findstr "archer-backend" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Backend: Running (port 8000)
) else (
    echo ✗ Backend: Not running
)

docker ps --filter "name=archer-gui" --format "{{.Names}}" | findstr "archer-gui" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ GUI: Running (port 7860)
) else (
    echo ✗ GUI: Not running
)

echo.
echo ARCHER URLs:
echo • Backend API: http://localhost:8000
echo • GUI: http://localhost:7860
echo • Ollama API: http://localhost:11434
echo • ChromaDB: http://localhost:8001
echo.
echo To stop ARCHER, run: docker-compose -f docker-compose.working.yml down
echo.
echo Press any key to exit (services will continue running in background)
pause >nul