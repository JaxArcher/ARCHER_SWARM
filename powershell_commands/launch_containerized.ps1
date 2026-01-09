# ARCHER Containerized Launch Script (PowerShell)
# This script launches ARCHER using Docker containers to avoid host dependency issues

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  Launching ARCHER (Containerized)" -ForegroundColor Cyan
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

Write-Host "Starting Docker services..." -ForegroundColor Yellow

# Start all services
docker-compose -f docker-compose.working.yml up -d

Write-Host "Waiting for services to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

# Check if services are running
$backendRunning = docker ps --filter "name=archer-backend" --format "{{.Names}}" 2>$null
$guiRunning = docker ps --filter "name=archer-gui" --format "{{.Names}}" 2>$null
$ollamaRunning = docker ps --filter "name=archer-ollama" --format "{{.Names}}" 2>$null

Write-Host ""
Write-Host "Service Status:" -ForegroundColor Cyan
if ($ollamaRunning) {
    Write-Host "✓ Ollama: Running (port 11434)" -ForegroundColor Green
} else {
    Write-Host "✗ Ollama: Not running" -ForegroundColor Red
}

if ($backendRunning) {
    Write-Host "✓ Backend: Running (port 8000)" -ForegroundColor Green
} else {
    Write-Host "✗ Backend: Not running" -ForegroundColor Red
}

if ($guiRunning) {
    Write-Host "✓ GUI: Running (port 7860)" -ForegroundColor Green
} else {
    Write-Host "✗ GUI: Not running" -ForegroundColor Red
}

Write-Host ""
Write-Host "ARCHER URLs:" -ForegroundColor Cyan
Write-Host "• Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "• GUI: http://localhost:7860" -ForegroundColor White
Write-Host "• Ollama API: http://localhost:11434" -ForegroundColor White
Write-Host "• ChromaDB: http://localhost:8001" -ForegroundColor White

Write-Host ""
Write-Host "To stop ARCHER, run: docker-compose -f docker-compose.working.yml down" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to exit (services will continue running)" -ForegroundColor Gray

# Keep script running to show logs
Write-Host "Press Ctrl+C to exit. Services will continue running in background." -ForegroundColor Gray
try {
    docker-compose -f docker-compose.working.yml logs -f
}
catch {
    Write-Host "Monitoring stopped. Services are still running." -ForegroundColor Yellow
}