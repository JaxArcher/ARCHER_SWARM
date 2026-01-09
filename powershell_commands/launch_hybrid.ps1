# ARCHER Hybrid Launch Script (PowerShell)
# Backend + TTS in containers, GUI on host with TTS support

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  Launching ARCHER (Hybrid Mode)" -ForegroundColor Cyan
Write-Host "  Backend + TTS: Containers" -ForegroundColor Cyan
Write-Host "  Desktop GUI: Host (with TTS)" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
try {
    $dockerVersion = docker --version 2>$null
    Write-Host "✓ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker not found or not running. Please install/start Docker Desktop." -ForegroundColor Red
    exit 1
}

# Change to project directory
Set-Location $PSScriptRoot

Write-Host "Starting containerized services..." -ForegroundColor Yellow

# Start backend and TTS services in containers
docker-compose -f docker-compose.working.yml up -d ollama chroma archer-backend

# Start TTS container separately (ensure it's running on port 5501)
# First try to start existing container
$startResult = docker start chatterbox 2>$null
if (-not $startResult) {
    # If container doesn't exist, create and run it
    Write-Host "Creating new Chatterbox TTS container..." -ForegroundColor Yellow
    docker run -d --name chatterbox -p 5501:5500 --gpus all chatterbox-tts:latest
}

Write-Host "Waiting for services to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 20

# Check if services are running
$backendRunning = docker ps --filter "name=archer-backend" --format "{{.Names}}" 2>$null
$ollamaRunning = docker ps --filter "name=archer-ollama" --format "{{.Names}}" 2>$null
$chromaRunning = docker ps --filter "name=archer-chroma" --format "{{.Names}}" 2>$null
$ttsRunning = docker ps --filter "name=chatterbox" --format "{{.Names}}" 2>$null

Write-Host ""
Write-Host "Container Service Status:" -ForegroundColor Cyan
if ($ollamaRunning) {
    Write-Host "✓ Ollama: Running (port 11434)" -ForegroundColor Green
} else {
    Write-Host "✗ Ollama: Not running" -ForegroundColor Red
}

if ($chromaRunning) {
    Write-Host "✓ ChromaDB: Running (port 8001)" -ForegroundColor Green
} else {
    Write-Host "✗ ChromaDB: Not running" -ForegroundColor Red
}

if ($backendRunning) {
    Write-Host "✓ Backend: Running (port 8000)" -ForegroundColor Green
} else {
    Write-Host "✗ Backend: Not running" -ForegroundColor Red
}

if ($ttsRunning) {
    Write-Host "✓ TTS (Chatterbox): Running" -ForegroundColor Green
} else {
    Write-Host "✗ TTS (Chatterbox): Not running" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Setting up host environment for GUI..." -ForegroundColor Yellow

# Set environment variables for host GUI
$env:PYTHONPATH = "$PSScriptRoot"
$env:OLLAMA_HOST = "localhost:11434"
$env:CHROMA_HOST = "localhost:8001"
$env:BACKEND_HOST = "localhost:8000"
$env:CHATTERBOX_HOST = "localhost:5501"
$env:ENABLE_GUI = "true"
$env:ENABLE_VISION = "false"
$env:ENABLE_TTS = "true"

Write-Host "Environment variables set:" -ForegroundColor White
Write-Host "• PYTHONPATH: $env:PYTHONPATH" -ForegroundColor White
Write-Host "• OLLAMA_HOST: $env:OLLAMA_HOST" -ForegroundColor White
Write-Host "• CHROMA_HOST: $env:CHROMA_HOST" -ForegroundColor White
Write-Host "• BACKEND_HOST: $env:BACKEND_HOST" -ForegroundColor White

Write-Host ""
Write-Host "Starting ARCHER Desktop GUI on host..." -ForegroundColor Yellow

# Check if virtual environment exists and activate
if (Test-Path ".venv\Scripts\activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & ".venv\Scripts\activate.ps1"
} else {
    Write-Host "Warning: Virtual environment not found. Using system Python." -ForegroundColor Yellow
}

# Start the desktop GUI
try {
    Write-Host "Launching archer_desktop_gui.py..." -ForegroundColor Green
    python archer_desktop_gui.py
} catch {
    Write-Host "Failed to start GUI: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Ensure Python dependencies are installed: pip install -r requirements.txt" -ForegroundColor White
    Write-Host "2. Check if all container services are running: docker ps" -ForegroundColor White
    Write-Host "3. View container logs: docker-compose -f docker-compose.working.yml logs" -ForegroundColor White
}

Write-Host ""
Write-Host "To stop ARCHER services: docker-compose -f docker-compose.working.yml down" -ForegroundColor Yellow