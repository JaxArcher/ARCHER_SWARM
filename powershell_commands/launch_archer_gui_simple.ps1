# ARCHER Simple GUI Launch Script
# This script launches ARCHER GUI with minimal dependencies

Write-Host "========================================="
Write-Host "  Launching ARCHER GUI (Simple Mode)"
Write-Host "========================================="
Write-Host ""

# Check if Docker is running
try {
    docker --version | Out-Null
    Write-Host "✓ Docker is available"
} catch {
    Write-Host "✗ ERROR: Docker not found or not running. Please install/start Docker Desktop."
    pause
    exit 1
}

# Clean up any existing conflicting containers
Write-Host "Cleaning up conflicting containers..."
try {
    docker stop chatterbox chatterbox-tts-cpu 2>$null | Out-Null
    docker rm chatterbox chatterbox-tts-cpu 2>$null | Out-Null
    Write-Host "✓ Cleaned up conflicting containers"
} catch {
    Write-Host "✓ No conflicting containers to clean up"
}

# Start only the essential services
Write-Host "Starting essential services..."

# Start Ollama (if not already running)
$ollamaRunning = docker ps --filter "name=ollama_server" --format "{{.Names}}" | Select-String -Pattern "ollama_server"
if (-not $ollamaRunning) {
    Write-Host "Starting Ollama server..."
    docker run -d --name ollama_server -p 11434:11434 -v ./ollama_data:/root/.ollama ollama/ollama:latest
    Start-Sleep -Seconds 5
}

# Start ChromaDB (if not already running)
$chromaRunning = docker ps --filter "name=archer-chroma" --format "{{.Names}}" | Select-String -Pattern "archer-chroma"
if (-not $chromaRunning) {
    Write-Host "Starting ChromaDB..."
    docker run -d --name archer-chroma -p 8001:8000 -v ./chroma_data:/chroma/chroma chromadb/chroma:latest
    Start-Sleep -Seconds 3
}

# Start backend (if not already running)
$backendRunning = docker ps --filter "name=archer_backend" --format "{{.Names}}" | Select-String -Pattern "archer_backend"
if (-not $backendRunning) {
    Write-Host "Starting ARCHER backend..."
    docker run -d --name archer_backend -p 8000:8000 -p 5001:5001 \
        -e OLLAMA_HOST=host.docker.internal -e CHROMA_HOST=host.docker.internal \
        -e ENABLE_GUI=false -e ENABLE_VISION=false \
        -v ${PWD}:/archer --workdir /archer \
        archer_project-backend
    Start-Sleep -Seconds 10
}

# Check service status
function Check-Service {
    param($containerName, $port, $description)
    
    $containerRunning = docker ps --filter "name=$containerName" --format "{{.Names}}" | Select-String -Pattern $containerName
    
    if ($containerRunning) {
        Write-Host "[OK] $description: Running (port $port)"
        return $true
    } else {
        Write-Host "[ERROR] $description: Not running"
        return $false
    }
}

$ollamaOk = Check-Service "ollama_server" "11434" "Ollama"
$backendOk = Check-Service "archer_backend" "8000" "Backend"

Write-Host ""
Write-Host "ARCHER URLs:"
Write-Host "• Backend API: http://localhost:8000"
Write-Host "• Ollama API: http://localhost:11434"
Write-Host "• ChromaDB: http://localhost:8001"
Write-Host ""

# Launch GUI directly (non-containerized for now)
Write-Host "Launching ARCHER Desktop GUI..."

# Set environment variables for GUI
$env:DISPLAY = ":0"
$env:QT_X11_NO_MITSHM = "1"
$env:LIBGL_ALWAYS_INDIRECT = "1"
$env:OLLAMA_HOST = "localhost:11434"
$env:CHROMA_HOST = "localhost:8001"
$env:BACKEND_HOST = "localhost:8000"
$env:ENABLE_GUI = "true"
$env:PYTHONPATH = "$PWD"

# Activate virtual environment
if (Test-Path "venv") {
    try {
        .\venv\Scripts\activate.ps1
        Write-Host "[OK] Virtual environment activated"
    } catch {
        Write-Host "[WARNING] Virtual environment activation failed: $_"
    }
}

# Launch GUI
Write-Host "Starting Python GUI..."
try {
    Start-Process -FilePath "python" -ArgumentList "archer_desktop_gui.py" -NoNewWindow
    Write-Host "[OK] ARCHER Desktop GUI should now be running"
    Write-Host ""
    Write-Host "To access the ARCHER Desktop GUI:"
    Write-Host "1. The PyQt6 window should appear automatically"
    Write-Host "2. If not, check for any error messages in this console"
    Write-Host "3. Test TTS and LLM functionality using the GUI controls"
    Write-Host ""
} catch {
    Write-Host "[ERROR] GUI launch failed: $_"
    Write-Host "Try running: python archer_desktop_gui.py"
    Write-Host ""
}

Write-Host "Press any key to exit (services will continue running in background)"
pause