# ARCHER Containerized GUI Launch Script
# This script launches ARCHER with proper containerized GUI support

Write-Host "========================================="
Write-Host "  Launching ARCHER (Containerized GUI)"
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

# Set environment variables for GUI
$env:DISPLAY = ":0"
$env:QT_X11_NO_MITSHM = "1"
$env:LIBGL_ALWAYS_INDIRECT = "1"

# Start Docker services
Write-Host "Starting Docker services..."
docker-compose -f docker-compose.working.yml up -d --build

Write-Host "Waiting for services to initialize..."
Start-Sleep -Seconds 15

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

$ollamaOk = Check-Service "archer-ollama" "11434" "Ollama"
$backendOk = Check-Service "archer-backend" "8000" "Backend"
$guiOk = Check-Service "archer-gui" "7860" "GUI"

Write-Host ""
Write-Host "ARCHER URLs:"
Write-Host "• Backend API: http://localhost:8000"
Write-Host "• GUI: http://localhost:7860"
Write-Host "• Ollama API: http://localhost:11434"
Write-Host "• ChromaDB: http://localhost:8001"
Write-Host ""

if ($ollamaOk -and $backendOk -and $guiOk) {
    Write-Host "✓ All services are running successfully!"
    Write-Host ""
    Write-Host "To access the ARCHER Desktop GUI:"
    Write-Host "1. Open your web browser"
    Write-Host "2. Navigate to: http://localhost:7860"
    Write-Host "3. The GUI should load with full TTS and LLM functionality"
    Write-Host ""
    Write-Host "To stop ARCHER, run: docker-compose -f docker-compose.working.yml down"
    Write-Host ""
} else {
    Write-Host "⚠ Some services failed to start. Check logs with:"
    Write-Host "docker-compose -f docker-compose.working.yml logs"
    Write-Host ""
}

Write-Host "Press any key to exit (services will continue running in background)"
pause