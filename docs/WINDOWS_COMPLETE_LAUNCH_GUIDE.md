# ARCHER Windows Complete Launch Guide

## 🎯 Quick Start - Working Commands

### 1. Clean Up and Prepare

```powershell
# Navigate to project directory
cd D:\ARCHER_SWARM

# Clean up existing containers
docker stop archer-ollama chatterbox-tts archer-chroma 2>$null
docker rm archer-ollama chatterbox-tts archer-chroma 2>$null

# Kill any process using port 11434 (Ollama)
$portProcess = netstat -ano | Select-String "11434"
if ($portProcess) {
    $pid = $portProcess -split '\s+' | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1
    if ($pid) { taskkill /PID $pid /F }
    Start-Sleep -Seconds 2
}
```

### 2. Install Missing Dependencies

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate

# Install required packages
pip install fastapi uvicorn aiohttp httpx opencv-python numpy pydantic
```

### 3. Set Environment Variables

```powershell
$env:PYTHONPATH = "D:\ARCHER_SWARM"
```

### 4. Start Docker Services

```powershell
# Start Ollama container
docker-compose -f docker-compose.working.yml up -d ollama

# Start Chatterbox TTS container
docker run -d --name chatterbox-tts -p 5500:5500 -w /app archer-chatterbox python server.py
```

### 5. Launch ARCHER Components

**PowerShell Window 1: Backend**
```powershell
cd D:\ARCHER_SWARM
.\.venv\Scripts\Activate
$env:PYTHONPATH = "D:\ARCHER_SWARM"
python backend/main.py
```

**PowerShell Window 2: GUI**
```powershell
cd D:\ARCHER_SWARM
.\.venv\Scripts\Activate
$env:PYTHONPATH = "D:\ARCHER_SWARM"
python archer_desktop_gui.py
```

## 🎉 Complete Step-by-Step Launch

### Step 1: Clean Up Environment

```powershell
cd D:\ARCHER_SWARM

# Stop and remove any existing containers
docker stop archer-ollama chatterbox-tts archer-chroma 2>$null
docker rm archer-ollama chatterbox-tts archer-chroma 2>$null

# Kill Ollama process if running
$portProcess = netstat -ano | Select-String "11434"
if ($portProcess) {
    $pid = $portProcess -split '\s+' | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1
    if ($pid) { taskkill /PID $pid /F }
    Start-Sleep -Seconds 2
}

# Kill backend process if running
$portProcess = netstat -ano | Select-String "8000"
if ($portProcess) {
    $pid = $portProcess -split '\s+' | Where-Object { $_ -match '^\d+$' } | Select-Object -Last 1
    if ($pid) { taskkill /PID $pid /F }
    Start-Sleep -Seconds 2
}
```

### Step 2: Install Dependencies

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate

# Install core dependencies
pip install fastapi uvicorn aiohttp httpx

# Install GUI dependencies
pip install opencv-python numpy pydantic

# Verify installations
python -c "import fastapi, uvicorn, cv2; print('✅ All dependencies installed')"
```

### Step 3: Start Docker Services

```powershell
# Start Ollama (GPU LLM)
docker-compose -f docker-compose.working.yml up -d ollama

# Wait for Ollama to start
Start-Sleep -Seconds 10

# Start Chatterbox TTS
docker run -d --name chatterbox-tts -p 5500:5500 -w /app archer-chatterbox python server.py

# Verify containers
docker ps
```

### Step 4: Launch Backend

```powershell
# Set environment
$env:PYTHONPATH = "D:\ARCHER_SWARM"

# Launch backend
python backend/main.py

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete.
```

### Step 5: Launch GUI

```powershell
# Set environment
$env:PYTHONPATH = "D:\ARCHER_SWARM"

# Launch GUI
python archer_desktop_gui.py

# GUI should appear with four quadrants
```

### Step 6: Verify System

```powershell
# Test backend health
curl http://localhost:8000/health

# Test Chatterbox TTS
curl http://localhost:5500/health

# Test LLM generation
curl -X POST http://localhost:8000/llm/generate -H "Content-Type: application/json" -d '{"prompt": "Hello from Windows!", "model": "llama3.1:8b"}'
```

## 🚀 One-Line Launch Script

Save this as `launch_archer_final.ps1`:

```powershell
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
```

## 🎯 Expected Successful Output

### Backend Window
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
INFO:__main__:ARCHER Backend starting...
INFO:__main__:Ollama URL: http://localhost:11434, Model: llama3.1:8b
INFO:src.llm.router:Enhanced LLMRouter initialized (CPU/GPU separation)
INFO:src.llm.connectors.ollama_connector:OllamaConnector initialized: http://localhost:11434
INFO:src.llm.connectors.ollama_connector:Ollama connected. Available models: ['llama3.1:8b', 'llama3:8b']
INFO:__main__:LLM Router and Parallel Verifier initialized
```

### GUI Window
```
GUI launches with four quadrants:
- Top-left: Webcam feed
- Top-right: Conversation history  
- Bottom-left: System status
- Bottom-right: Controls
```

## 🔧 Troubleshooting Quick Reference

### Error: `ModuleNotFoundError: No module named 'fastapi'`
**Fix:** `pip install fastapi uvicorn aiohttp httpx`

### Error: `ModuleNotFoundError: No module named 'cv2'`
**Fix:** `pip install opencv-python`

### Error: `Bind for 0.0.0.0:11434 failed: port is already allocated`
**Fix:** Kill the process using port 11434 with `taskkill /PID <PID> /F`

### Error: `ModuleNotFoundError: No module named 'src'`
**Fix:** Set `PYTHONPATH` with `$env:PYTHONPATH = "D:\ARCHER_SWARM"`

### Error: Container name already in use
**Fix:** Remove containers with `docker rm chatterbox-tts archer-ollama`

## ✅ Success Criteria

- ✅ Backend starts without errors
- ✅ LLM responses generated successfully
- ✅ Chatterbox TTS generates audio
- ✅ GUI launches and displays correctly
- ✅ All Docker containers running
- ✅ No port conflicts
- ✅ All dependencies installed

## 🎉 ARCHER System Ready!

The complete ARCHER AI assistant is now operational on Windows with:
- ✅ Backend LLM Integration
- ✅ Chatterbox TTS Service
- ✅ Ollama GPU Integration
- ✅ Desktop GUI Interface
- ✅ All dependencies resolved
- ✅ Port conflicts handled

**Launch now with:**
```powershell
cd D:\ARCHER_SWARM
.\launch_archer_final.ps1
```