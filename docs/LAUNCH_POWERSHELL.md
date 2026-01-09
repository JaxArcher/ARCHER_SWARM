# ARCHER PowerShell Launch Commands

## 🎯 Quick Launch Commands

### 1. Launch Backend
```powershell
cd D:\ARCHER_SWARM
.\.venv\Scripts\Activate
$env:PYTHONPATH = "D:\ARCHER_SWARM"
python backend/main.py
```

### 2. Test Backend Health
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/health"
```

### 3. Test LLM Generation
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/llm/generate" -Method Post `
  -ContentType "application/json" `
  -Body '{"prompt": "Hello from ARCHER!", "model": "llama3.1:8b", "session_id": "test"}'
```

### 4. Test Agent Invoke
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/agent/invoke" -Method Post `
  -ContentType "application/json" `
  -Body '{"messages": [{"role": "user", "content": "Hello"}]}'
```

### 5. Watch Backend Logs
```powershell
Get-Content -Path "backend.log" -Wait | Where-Object { $_ -match "422|error|Error" }
```

### 6. Launch GUI
```powershell
.\.venv\Scripts\Activate
pip install PyQt6 PyQt6-Qt6 PyQt6-sip
python archer_desktop_gui.py
```

## 🎯 Complete Launch Script

Save this as `launch_final.ps1`:

```powershell
<#
ARCHER Final PowerShell Launch Script
#>

# Configuration
$projectRoot = "D:\ARCHER_SWARM"

try {
    # Set environment
    cd $projectRoot
    .\.venv\Scripts\Activate
    $env:PYTHONPATH = $projectRoot
    
    Write-Host "🚀 Starting ARCHER AI Assistant..." -ForegroundColor Cyan
    
    # Launch backend in background
    Write-Host "🔧 Starting backend..." -ForegroundColor Cyan
    $backendProcess = Start-Process -FilePath "python" -ArgumentList "backend/main.py" -WorkingDirectory $projectRoot -NoNewWindow -PassThru
    
    # Wait for backend
    Start-Sleep -Seconds 5
    
    # Test backend health
    try {
        $healthResponse = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get -ErrorAction Stop
        if ($healthResponse.StatusCode -eq 200) {
            Write-Host "✅ Backend is healthy" -ForegroundColor Green
        }
    } catch {
        Write-Host "❌ Backend health check failed: $_" -ForegroundColor Red
    }
    
    # Test LLM generation
    try {
        $llmResponse = Invoke-WebRequest -Uri "http://localhost:8000/llm/generate" -Method Post `
            -Body '{"prompt": "Test", "model": "llama3.1:8b"}' `
            -ContentType "application/json" -ErrorAction Stop
        if ($llmResponse.StatusCode -eq 200) {
            Write-Host "✅ LLM generation working" -ForegroundColor Green
        }
    } catch {
        Write-Host "❌ LLM test failed: $_" -ForegroundColor Red
    }
    
    # Install GUI dependencies
    Write-Host "📦 Installing GUI dependencies..." -ForegroundColor Cyan
    pip install PyQt6 PyQt6-Qt6 PyQt6-sip
    
    # Launch GUI
    Write-Host "🖥️  Starting GUI..." -ForegroundColor Cyan
    $guiProcess = Start-Process -FilePath "python" -ArgumentList "archer_desktop_gui.py" -WorkingDirectory $projectRoot -NoNewWindow -PassThru
    
    Write-Host "✅ ARCHER launched!" -ForegroundColor Green
    Write-Host "   Backend: http://localhost:8000" -ForegroundColor DarkGray
    Write-Host "   GUI: Should be visible" -ForegroundColor DarkGray
    
    # Monitor processes
    Write-Host "🔄 Monitoring... (Ctrl+C to exit)" -ForegroundColor Cyan
    
    while ($true) {
        $backendRunning = -not $backendProcess.HasExited
        $guiRunning = -not $guiProcess.HasExited
        
        $status = @()
        if ($backendRunning) { $status += "✅ Backend" } else { $status += "❌ Backend" }
        if ($guiRunning) { $status += "✅ GUI" } else { $status += "❌ GUI" }
        
        Write-Host "   $($status -join "  ")" -NoNewline
        Start-Sleep -Seconds 5
        [System.Console]::SetCursorPosition(0, [System.Console]::CursorTop)
    }
    
} catch {
    Write-Host "❌ Launch failed: $_" -ForegroundColor Red
}
```

## 🎯 Expected Results

- ✅ **Backend**: Running on http://localhost:8000
- ✅ **LLM Generation**: Working with proper responses
- ✅ **GUI**: Launches and displays correctly
- ✅ **TTS**: Audio generation working
- ✅ **End-to-End**: Complete system operational

## 🔧 Troubleshooting

### If you get 422 errors:
```powershell
# Check backend logs
Get-Content -Path "backend.log" -Wait | Where-Object { $_ -match "422" }

# Test with explicit session_id
Invoke-WebRequest -Uri "http://localhost:8000/llm/generate" -Method Post `
  -Body '{"prompt": "Test", "model": "llama3.1:8b", "session_id": "test"}' `
  -ContentType "application/json"
```

### If TTS doesn't play audio:
```powershell
# Install audio libraries
pip install sounddevice soundfile playsound

# Test audio playback
python -c "import sounddevice as sd; import numpy as np; sd.play(np.random.uniform(-0.1, 0.1, 44100), 44100); sd.wait()"
```

**Use these PowerShell commands to launch and test the ARCHER system!** 🎉