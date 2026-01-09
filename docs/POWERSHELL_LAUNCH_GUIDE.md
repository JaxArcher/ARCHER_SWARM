# ARCHER PowerShell Launch Guide

## Quick Start

### 1. Set Environment Variables and Activate Virtual Environment

```powershell
# Navigate to project directory
cd D:\ARCHER_SWARM

# Activate virtual environment
.\.venv\Scripts\Activate

# Set PYTHONPATH to the project root
$env:PYTHONPATH = "D:\ARCHER_SWARM"

# Optional: Set CUDA and other environment variables if needed
$env:CUDA_VISIBLE_DEVICES = "0"
```

### 2. Clean Up Existing Containers and Start Docker Services

```powershell
# Clean up existing containers first
docker stop archer-ollama chatterbox-tts archer-chroma 2>$null
docker rm archer-ollama chatterbox-tts archer-chroma 2>$null

# Find and kill any process using port 11434 (Ollama)
$portProcess = netstat -ano | Select-String "11434"
if ($portProcess) {
    $pid = $portProcess -split '\s+' | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1
    if ($pid) { taskkill /PID $pid /F }
    Start-Sleep -Seconds 2
}

# Start Ollama container (GPU LLM)
docker-compose -f docker-compose.working.yml up -d ollama

# Start Chatterbox TTS container (primary TTS engine)
docker run -d --name chatterbox-tts -p 5500:5500 -w /app archer-chatterbox python server.py

# Start ChromaDB container (optional, for vector database)
docker-compose -f docker-compose.working.yml up -d chroma

# Verify containers are running
docker ps
```

### 3. Start Backend Server

```powershell
# In a new terminal window
cd D:\ARCHER_SWARM
python3 backend/main.py

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete.
```

### 4. Start Desktop GUI

```powershell
# In another terminal window
cd D:\ARCHER_SWARM
python3 archer_desktop_gui.py

# The GUI should appear with four quadrants:
# - Top-left: Webcam feed
# - Top-right: Conversation history
# - Bottom-left: System status
# - Bottom-right: Controls
```

### 5. Test the System

```powershell
# Test backend health
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","ollama_url":"http://localhost:11434","lmstudio_url":"http://169.254.123.237:1234/v1","mem0_available":false}

# Test LLM generation
curl -X POST http://localhost:8000/llm/generate -H "Content-Type: application/json" -d '{"prompt": "Hello, how are you?", "model": "llama3.1:8b"}'

# Expected response:
# {"response":"I'm just a language model...","status":"success","tokens":51}
```

## Complete Launch Script

Save this as `launch_archer.ps1`:

```powershell
<#
ARCHER Launch Script
Launches all components of the ARCHER AI assistant
#>

# Configuration
$projectRoot = "D:\ARCHER_SWARM"
$pythonExe = "python"  # Use "python" on Windows, "python3" on Linux/Mac

# Set environment variables
$env:PYTHONPATH = $projectRoot
$env:CUDA_VISIBLE_DEVICES = "0"

Write-Host "🚀 Starting ARCHER AI Assistant..." -ForegroundColor Cyan

# Check if Docker is running
try {
    docker --version | Out-Null
    Write-Host "✅ Docker is available" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker not found. Please install Docker Desktop." -ForegroundColor Red
    exit 1
}

# Start Docker services
Write-Host "🐳 Starting Docker containers..." -ForegroundColor Cyan
cd $projectRoot

# Start Ollama container
try {
    docker-compose -f docker-compose.working.yml up -d ollama
    Start-Sleep -Seconds 5
    
    $ollamaStatus = docker ps --filter "name=ollama" --format "{{.Status}}"
    if ($ollamaStatus -like "*Up*") {
        Write-Host "✅ Ollama container started" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Ollama container may still be starting..." -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Failed to start Ollama container: $_" -ForegroundColor Red
}

# Start ChromaDB container (optional)
try {
    docker-compose -f docker-compose.working.yml up -d chroma
    Start-Sleep -Seconds 3
    
    $chromaStatus = docker ps --filter "name=chroma" --format "{{.Status}}"
    if ($chromaStatus -like "*Up*") {
        Write-Host "✅ ChromaDB container started" -ForegroundColor Green
    } else {
        Write-Host "⚠️  ChromaDB container may still be starting..." -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Failed to start ChromaDB container: $_" -ForegroundColor Red
}

# Start Backend Server
Write-Host "🔧 Starting backend server..." -ForegroundColor Cyan

# Create a new process for backend
$backendProcess = Start-Process -FilePath $pythonExe -ArgumentList "backend/main.py" -WorkingDirectory $projectRoot -NoNewWindow -PassThru

# Wait for backend to start
Start-Sleep -Seconds 10

# Test backend health
try {
    $healthResponse = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -ErrorAction Stop
    if ($healthResponse.status -eq "healthy") {
        Write-Host "✅ Backend server is healthy" -ForegroundColor Green
        Write-Host "   Ollama URL: $($healthResponse.ollama_url)" -ForegroundColor DarkGray
        Write-Host "   LM Studio URL: $($healthResponse.lmstudio_url)" -ForegroundColor DarkGray
    } else {
        Write-Host "⚠️  Backend health check failed" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Backend not responding: $_" -ForegroundColor Red
}

# Start Desktop GUI
Write-Host "🖥️  Starting desktop GUI..." -ForegroundColor Cyan

# Create a new process for GUI
$guiProcess = Start-Process -FilePath $pythonExe -ArgumentList "archer_desktop_gui.py" -WorkingDirectory $projectRoot -NoNewWindow -PassThru

Start-Sleep -Seconds 5

Write-Host "✅ ARCHER AI Assistant is now running!" -ForegroundColor Green
Write-Host "" -ForegroundColor Cyan
Write-Host "📊 System Status:" -ForegroundColor Cyan
Write-Host "   - Backend: http://localhost:8000" -ForegroundColor DarkGray
Write-Host "   - Ollama: http://localhost:11434" -ForegroundColor DarkGray
Write-Host "   - GUI: Should be visible on your desktop" -ForegroundColor DarkGray
Write-Host "" -ForegroundColor Cyan
Write-Host "💬 You can now interact with ARCHER!" -ForegroundColor Cyan
Write-Host "   - Speak to the microphone for voice interaction" -ForegroundColor DarkGray
Write-Host "   - Use the GUI controls for manual input" -ForegroundColor DarkGray
Write-Host "   - The system supports PC control, reminders, and conversation" -ForegroundColor DarkGray

# Keep the script running to monitor processes
Write-Host "" -ForegroundColor Cyan
Write-Host "🔄 Monitoring processes... (Press Ctrl+C to exit)" -ForegroundColor Cyan

try {
    while ($true) {
        # Check if processes are still running
        $backendRunning = $false
        $guiRunning = $false
        
        try {
            $backendRunning = -not $backendProcess.HasExited
        } catch {}
        
        try {
            $guiRunning = -not $guiProcess.HasExited
        } catch {}
        
        # Display status
        $status = @()
        if ($backendRunning) { $status += "✅ Backend" } else { $status += "❌ Backend" }
        if ($guiRunning) { $status += "✅ GUI" } else { $status += "❌ GUI" }
        
        Write-Host "   $($status -join "  ")" -NoNewline
        
        # Check backend health periodically
        try {
            $healthResponse = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -ErrorAction SilentlyContinue
            if ($healthResponse -and $healthResponse.status -eq "healthy") {
                Write-Host "  🩺 Healthy" -NoNewline -ForegroundColor Green
            }
        } catch {}
        
        Start-Sleep -Seconds 5
        [System.Console]::SetCursorPosition(0, [System.Console]::CursorTop)
    }
} catch [System.Management.Automation.Host.HostException] {
    # Ctrl+C pressed
    Write-Host "" -ForegroundColor Cyan
    Write-Host "🛑 Shutting down ARCHER..." -ForegroundColor Cyan
    
    # Clean up processes
    try { $backendProcess | Stop-Process -Force } catch {}
    try { $guiProcess | Stop-Process -Force } catch {}
    
    Write-Host "✅ Cleanup complete" -ForegroundColor Green
}

## Troubleshooting

### Common Issues and Solutions

#### 1. Port 11434 already in use (Ollama conflict)

**Symptom:** `Bind for 0.0.0.0:11434 failed: port is already allocated`

**Solution:**
```powershell
# Find the process using port 11434
$portProcess = netstat -ano | Select-String "11434"

# Kill the process
if ($portProcess) {
    $pid = $portProcess -split '\s+' | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1
    if ($pid) { taskkill /PID $pid /F }
}
```

#### 2. ModuleNotFoundError: No module named 'fastapi'

**Symptom:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```powershell
# Activate virtual environment and install dependencies
.\.venv\Scripts\Activate
pip install fastapi uvicorn aiohttp httpx opencv-python numpy pydantic
```

#### 3. ModuleNotFoundError: No module named 'cv2'

**Symptom:** `ModuleNotFoundError: No module named 'cv2'`

**Solution:**
```powershell
.\.venv\Scripts\Activate
pip install opencv-python
```

#### 4. Container name already in use

**Symptom:** `Conflict. The container name "/chatterbox-tts" is already in use`

**Solution:**
```powershell
# Remove existing containers
docker stop chatterbox-tts archer-ollama 2>$null
docker rm chatterbox-tts archer-ollama 2>$null
```

#### 5. PYTHONPATH not set

**Symptom:** `ModuleNotFoundError: No module named 'src'`

**Solution:**
```powershell
$env:PYTHONPATH = "D:\ARCHER_SWARM"
```

#### 6. Virtual environment not activated

**Symptom:** Python packages not found even after installation

**Solution:**
```powershell
.\.venv\Scripts\Activate
```

#### 7. Port 8000 already in use (Backend conflict)

**Symptom:** Backend fails to start with port error

**Solution:**
```powershell
# Find and kill the process
$portProcess = netstat -ano | Select-String "8000"
if ($portProcess) {
    $pid = $portProcess -split '\s+' | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1
    if ($pid) { taskkill /PID $pid /F }
}
```

#### 8. Docker not running

**Symptom:** Docker commands fail with connection errors

**Solution:**
```powershell
# Start Docker Desktop manually
# Ensure WSL 2 is enabled
wsl --set-default-version 2
```

#### 9. PowerShell script syntax errors

**Symptom:** Script fails with parsing errors

**Solution:** Use the manual launch approach or the corrected launch script

#### 10. Missing Python dependencies

**Symptom:** Various import errors

**Solution:**
```powershell
.\.venv\Scripts\Activate
pip install -r requirements.txt
```