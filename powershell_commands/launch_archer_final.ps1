<#
ARCHER Final Launch Script - Windows
Complete working launch sequence with error handling
#>

# Configuration
$projectRoot = "D:\ARCHER_SWARM"

try {
    # Clean up
    Write-Host "🧹 Cleaning up environment..." -ForegroundColor Cyan
    docker stop archer-ollama chatterbox-tts archer-chroma 2>$null
    docker rm archer-ollama chatterbox-tts archer-chroma 2>$null
    
    # Kill port conflicts
    $ports = @("11434", "8000", "5500")
    foreach ($port in $ports) {
        $portProcess = netstat -ano | Select-String $port
        if ($portProcess) {
            $pid = $portProcess -split '\s+' | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1
            if ($pid) { taskkill /PID $pid /F 2>$null }
        }
    }
    
    # Activate virtual environment
    Write-Host "🐍 Activating virtual environment..." -ForegroundColor Cyan
    .\.venv\Scripts\Activate
    
    # Set PYTHONPATH
    $env:PYTHONPATH = $projectRoot
    
    # Install dependencies if needed
    Write-Host "📦 Checking dependencies..." -ForegroundColor Cyan
    try {
        python -c "import fastapi, cv2" 2>$null
        Write-Host "✅ Dependencies already installed" -ForegroundColor Green
    } catch {
        Write-Host "🔧 Installing missing dependencies..." -ForegroundColor Yellow
        pip install fastapi uvicorn aiohttp httpx opencv-python numpy pydantic
    }
    
    # Start Docker services
    Write-Host "🐳 Starting Docker containers..." -ForegroundColor Cyan
    docker-compose -f docker-compose.working.yml up -d ollama
    docker run -d --name chatterbox-tts -p 5500:5500 -w /app archer-chatterbox python server.py
    Start-Sleep -Seconds 10
    
    # Start backend
    Write-Host "🔧 Starting backend..." -ForegroundColor Cyan
    $backendProcess = Start-Process -FilePath "python" -ArgumentList "backend/main.py" -WorkingDirectory $projectRoot -NoNewWindow -PassThru
    
    # Start GUI
    Write-Host "🖥️  Starting GUI..." -ForegroundColor Cyan
    $guiProcess = Start-Process -FilePath "python" -ArgumentList "archer_desktop_gui.py" -WorkingDirectory $projectRoot -NoNewWindow -PassThru
    
    Write-Host "✅ ARCHER launched successfully!" -ForegroundColor Green
    Write-Host "   Backend: http://localhost:8000" -ForegroundColor DarkGray
    Write-Host "   TTS: http://localhost:5500" -ForegroundColor DarkGray
    Write-Host "   GUI: Should be visible" -ForegroundColor DarkGray
    
} catch {
    Write-Host "❌ Launch failed: $_" -ForegroundColor Red
}