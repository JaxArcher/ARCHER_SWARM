# ARCHER Windows Launch Guide

## Quick Start for Windows

### 1. Set Environment Variables

```powershell
# Set PYTHONPATH to the project root
$env:PYTHONPATH = "D:\ARCHER_SWARM"

# Optional: Set CUDA and other environment variables if needed
$env:CUDA_VISIBLE_DEVICES = "0"
```

### 2. Start Docker Services

```powershell
# Navigate to project directory
cd D:\ARCHER_SWARM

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
# In a new PowerShell window
cd D:\ARCHER_SWARM
python backend/main.py

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete.
```

### 4. Start Desktop GUI

```powershell
# In another PowerShell window
cd D:\ARCHER_SWARM
python archer_desktop_gui.py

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

# Test Chatterbox TTS
curl http://localhost:5500/health

# Expected response:
# {"status":"ok"}
```

## Windows-Specific Notes

### Python Command
- On Windows, use `python` instead of `python3`
- Make sure Python is in your PATH

### Docker Desktop
- Ensure Docker Desktop is running
- Make sure WSL 2 is enabled for best performance
- GPU support requires NVIDIA Container Toolkit

### Audio Devices
- For TTS audio playback, ensure you have speakers/headphones connected
- The audio playback warning in logs is normal if no audio device is available

### Common Windows Issues

#### 1. Python not found
```powershell
# Check if Python is installed
python --version

# If not installed, download from https://www.python.org/downloads/
# Make sure to check "Add Python to PATH" during installation
```

#### 2. Docker not found
```powershell
# Install Docker Desktop from https://www.docker.com/products/docker-desktop/
# Enable WSL 2 integration
# Restart your computer after installation
```

#### 3. CUDA/GPU issues
```powershell
# Ensure you have NVIDIA drivers installed
# Install CUDA Toolkit from https://developer.nvidia.com/cuda-downloads
# Install cuDNN from https://developer.nvidia.com/cudnn
```

#### 4. Port conflicts
```powershell
# Check for port conflicts
netstat -ano | findstr "8000\|5500\|11434"

# Kill conflicting processes
taskkill /PID <PID> /F
```

## Complete Windows Launch Script

Save this as `launch_archer_windows.ps1`:

```powershell
<#
ARCHER Windows Launch Script
Launches all components of the ARCHER AI assistant on Windows
#>

# Configuration
$projectRoot = "D:\ARCHER_SWARM"
$pythonExe = "python"  # Windows uses "python" not "python3"

# Set environment variables
$env:PYTHONPATH = $projectRoot
$env:CUDA_VISIBLE_DEVICES = "0"

Write-Host "🚀 Starting ARCHER AI Assistant on Windows..." -ForegroundColor Cyan

# Check if Python is available
try {
    $pythonVersion = python --version
    Write-Host "✅ Python is available: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python and add to PATH." -ForegroundColor Red
    Write-Host "Download from: https://www.python.org/downloads/" -ForegroundColor Red
    exit 1
}

# Check if Docker is running
try {
    docker --version | Out-Null
    Write-Host "✅ Docker is available" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker not found. Please install Docker Desktop." -ForegroundColor Red
    Write-Host "Download from: https://www.docker.com/products/docker-desktop/" -ForegroundColor Red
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

# Start Chatterbox TTS container
try {
    docker run -d --name chatterbox-tts -p 5500:5500 -w /app archer-chatterbox python server.py
    Start-Sleep -Seconds 15
    
    $chatterboxStatus = docker ps --filter "name=chatterbox-tts" --format "{{.Status}}"
    if ($chatterboxStatus -like "*Up*") {
        Write-Host "✅ Chatterbox TTS container started" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Chatterbox TTS container may still be starting..." -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Failed to start Chatterbox TTS container: $_" -ForegroundColor Red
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
Write-Host "   - Chatterbox TTS: http://localhost:5500" -ForegroundColor DarkGray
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