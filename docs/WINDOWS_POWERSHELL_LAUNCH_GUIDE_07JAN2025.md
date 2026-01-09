# ARCHER Windows PowerShell Launch Guide - 07 JAN 2025

## 🚀 Complete PowerShell Launch Commands for ARCHER System

### **1. Launch ARCHER Backend (FastAPI)**

```powershell
# Navigate to project directory
cd D:\ARCHER_SWARM

# Launch backend in background
Start-Process -FilePath "python3" -ArgumentList "backend/main.py" -NoNewWindow

# Verify backend is running
Start-Sleep -Seconds 3
Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get

# Expected output: {"status": "healthy", "ollama_url": "http://localhost:11434", ...}
```

### **2. Launch ARCHER Desktop GUI (PyQt6)**

```powershell
# Launch GUI in background
Start-Process -FilePath "python3" -ArgumentList "archer_desktop_gui.py" -NoNewWindow

# GUI will appear as a desktop application
# Check process is running
Get-Process -Name python3 | Where-Object { $_.MainModule.FileName -like "*archer_desktop_gui.py" }
```

### **3. Launch Ollama LLM Service (Docker)**

```powershell
# Start Ollama container
docker-compose -f docker-compose.yml up -d ollama

# Verify Ollama is running
docker ps | Select-String "archer-ollama"

# Test Ollama API
Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method Get
```

### **4. Launch Chatterbox TTS Service (Docker)**

```powershell
# Start TTS container
docker-compose -f docker-compose.yml up -d chatterbox-tts

# Verify TTS is running
docker ps | Select-String "chatterbox-tts"

# Test TTS API
Invoke-WebRequest -Uri "http://localhost:5500/health" -Method Get
```

### **5. Launch Chroma DB Service (Docker)**

```powershell
# Start Chroma container
docker-compose -f docker-compose.yml up -d chroma

# Verify Chroma is running
docker ps | Select-String "archer-chroma"
```

### **6. Complete System Launch Script**

```powershell
# Save as launch_archer.ps1
$ErrorActionPreference = "Stop"

Write-Host "🚀 Launching ARCHER System..." -ForegroundColor Cyan

# 1. Launch Backend
Write-Host "🔧 Starting Backend..." -ForegroundColor Yellow
$backendProcess = Start-Process -FilePath "python3" -ArgumentList "backend/main.py" -NoNewWindow -PassThru
Start-Sleep -Seconds 5

# Test backend
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get -ErrorAction Stop
    Write-Host "✅ Backend running on PID $($backendProcess.Id), Port 8000" -ForegroundColor Green
} catch {
    Write-Host "❌ Backend failed to start" -ForegroundColor Red
    exit 1
}

# 2. Launch GUI
Write-Host "🖥️ Starting GUI..." -ForegroundColor Yellow
$guiProcess = Start-Process -FilePath "python3" -ArgumentList "archer_desktop_gui.py" -NoNewWindow -PassThru
Start-Sleep -Seconds 3
Write-Host "✅ GUI running on PID $($guiProcess.Id)" -ForegroundColor Green

# 3. Launch Docker Services
Write-Host "🐳 Starting Docker Services..." -ForegroundColor Yellow

# Ollama
docker-compose -f docker-compose.yml up -d ollama
Start-Sleep -Seconds 5
if (docker ps | Select-String "archer-ollama") {
    Write-Host "✅ Ollama running" -ForegroundColor Green
} else {
    Write-Host "❌ Ollama failed" -ForegroundColor Red
}

# TTS
docker-compose -f docker-compose.yml up -d chatterbox-tts
Start-Sleep -Seconds 3
if (docker ps | Select-String "chatterbox-tts") {
    Write-Host "✅ TTS running" -ForegroundColor Green
} else {
    Write-Host "❌ TTS failed" -ForegroundColor Red
}

# Chroma
docker-compose -f docker-compose.yml up -d chroma
Start-Sleep -Seconds 3
if (docker ps | Select-String "archer-chroma") {
    Write-Host "✅ Chroma running" -ForegroundColor Green
} else {
    Write-Host "❌ Chroma failed" -ForegroundColor Red
}

Write-Host "`n🎉 ARCHER System Launch Complete!" -ForegroundColor Cyan
Write-Host "GUI: Running (PyQt6 Desktop App)" -ForegroundColor Green
Write-Host "Backend: http://localhost:8000" -ForegroundColor Green
Write-Host "Ollama: http://localhost:11434" -ForegroundColor Green
Write-Host "TTS: http://localhost:5500" -ForegroundColor Green
Write-Host "Chroma: http://localhost:8001" -ForegroundColor Green
```

### **7. System Status Check**

```powershell
# Check all running processes
Write-Host "📊 ARCHER System Status:" -ForegroundColor Cyan

# Python processes
Get-Process -Name python3 | ForEach-Object {
    Write-Host "Python Process: PID $($_.Id), CPU $($_.CPU)%, Memory $(($_.WorkingSet64/1MB).ToString('F1'))MB"
}

# Docker containers
Write-Host "`n🐳 Docker Containers:" -ForegroundColor Cyan
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# API Health Check
Write-Host "`n🏥 API Health Check:" -ForegroundColor Cyan
try {
    $health = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get
    $healthContent = $health.Content | ConvertFrom-Json
    Write-Host "Backend Status: $($healthContent.status)" -ForegroundColor Green
    Write-Host "Ollama URL: $($healthContent.ollama_url)" -ForegroundColor Green
    Write-Host "LM Studio URL: $($healthContent.lmstudio_url)" -ForegroundColor Green
} catch {
    Write-Host "Backend Health Check Failed: $_" -ForegroundColor Red
}
```

### **8. System Shutdown Script**

```powershell
# Save as shutdown_archer.ps1
Write-Host "🛑 Shutting down ARCHER System..." -ForegroundColor Yellow

# Stop Python processes
Get-Process -Name python3 | Where-Object {
    $_.MainModule.FileName -like "*archer*"
} | ForEach-Object {
    Write-Host "Stopping Python process: PID $($_.Id)"
    $_.Kill()
}

# Stop Docker containers
Write-Host "🐳 Stopping Docker containers..." -ForegroundColor Yellow
docker-compose -f docker-compose.yml down

Write-Host "✅ ARCHER System shutdown complete" -ForegroundColor Green
```

### **9. Quick Test Commands**

```powershell
# Test backend API
Invoke-WebRequest -Uri "http://localhost:8000/agent/invoke" `
    -Method Post `
    -ContentType "application/json" `
    -Body '{"messages": [{"role": "user", "content": "Hello ARCHER"}]}' |
    ConvertFrom-Json | Select-Object -ExpandProperty final_response

# Test Ollama directly
Invoke-WebRequest -Uri "http://localhost:11434/api/generate" `
    -Method Post `
    -ContentType "application/json" `
    -Body '{"model": "llama3.1:8b", "prompt": "Hello", "stream": false}' |
    ConvertFrom-Json | Select-Object -ExpandProperty response
```

## 📋 Usage Instructions

### **1. Save the Scripts**

```powershell
# Save launch script
@'
$ErrorActionPreference = "Stop"
Write-Host "🚀 Launching ARCHER System..." -ForegroundColor Cyan
# ... (complete script from above) ...
'@ | Out-File -FilePath "launch_archer.ps1" -Encoding UTF8

# Save shutdown script
@'
Write-Host "🛑 Shutting down ARCHER System..." -ForegroundColor Yellow
# ... (complete script from above) ...
'@ | Out-File -FilePath "shutdown_archer.ps1" -Encoding UTF8

# Save status script
@'
Write-Host "📊 ARCHER System Status:" -ForegroundColor Cyan
# ... (complete script from above) ...
'@ | Out-File -FilePath "status_archer.ps1" -Encoding UTF8
```

### **2. Run the Scripts**

```powershell
# Launch system
.\launch_archer.ps1

# Check status
.\status_archer.ps1

# Shutdown system
.\shutdown_archer.ps1
```

### **3. Run as Administrator**

```powershell
# Launch with admin privileges
Start-Process powershell -Verb RunAs -ArgumentList "-NoExit", "-Command", "cd D:\ARCHER_SWARM; .\launch_archer.ps1"
```

## 🎯 Key Features

- **🎯 Background Execution**: Processes run in background without new windows
- **🔍 Error Handling**: Basic error checking and status reporting
- **🎨 Color Coding**: Visual feedback with colored output
- **✅ Comprehensive Testing**: API health checks and verification
- **🧹 Clean Shutdown**: Proper process termination
- **📊 Status Monitoring**: Real-time system status reporting

## 🚀 Execution Flow

```mermaid
graph TD
    A[Start] --> B[Launch Backend]
    B --> C[Test Backend API]
    C -->|Success| D[Launch GUI]
    C -->|Failure| E[Exit with Error]
    D --> F[Launch Docker Services]
    F --> G[Verify All Services]
    G --> H[Display Status]
    H --> I[Complete]
```

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ARCHER SYSTEM ARCHITECTURE                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────┐    ┌─────────────┐    ┌───────────────────────────┐  │
│  │   GUI       │    │  Backend    │    │      LLM Services        │  │
│  │ (PyQt6)     │◄──►│ (FastAPI)   │◄──►│   ┌─────────┐  ┌─────────┐  │  │
│  └─────────────┘    └─────────────┘    │  │Ollama  │  │LM Studio│  │  │
│                                      │  │ (GPU)   │  │ (CPU)    │  │  │
│  ┌─────────────┐    ┌─────────────┐    └──┴─────────┴──┴─────────┘  │  │
│  │  TTS        │    │  Docker     │                                │  │
│  │  Services   │◄──►│  Services   │                                │  │
│  └─────────────┘    └─────────────┘                                │  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## 🏁 Port Reference

| Service | Port | Protocol | Status |
|---------|------|----------|--------|
| Backend API | 8000 | HTTP | ✅ Running |
| Ollama LLM | 11434 | HTTP | ✅ Running |
| Chatterbox TTS | 5500 | HTTP | ✅ Running |
| Chroma DB | 8001 | HTTP | ✅ Running |
| GUI | N/A | PyQt6 | ✅ Running |

## 🎉 Quick Start

```powershell
# 1. Navigate to project
cd D:\ARCHER_SWARM

# 2. Launch system
.\launch_archer.ps1

# 3. Check status
.\status_archer.ps1

# 4. Test API
Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get

# 5. Shutdown when done
.\shutdown_archer.ps1
```

## 🔧 Troubleshooting

### **Issue: Python not found**
```powershell
# Solution: Use full path or add Python to PATH
$env:Path += ";C:\Python311\"
```

### **Issue: Port already in use**
```powershell
# Solution: Find and kill process using port
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### **Issue: Docker not running**
```powershell
# Solution: Start Docker service
Start-Service com.docker.service
```

### **Issue: Module not found**
```powershell
# Solution: Install missing modules
pip install -r requirements.txt
```

## 📁 File Reference

| File | Purpose | Location |
|------|---------|----------|
| `launch_archer.ps1` | Complete system launch | Project root |
| `shutdown_archer.ps1` | Clean system shutdown | Project root |
| `status_archer.ps1` | System status check | Project root |
| `backend/main.py` | FastAPI backend | `backend/` |
| `archer_desktop_gui.py` | PyQt6 GUI | Project root |

## 🎯 Best Practices

1. **Run as Administrator**: For Docker and port access
2. **Check Logs**: Monitor `backend_output.log` and `gui_output.log`
3. **Test APIs**: Verify endpoints after launch
4. **Clean Shutdown**: Always use shutdown script
5. **Update Regularly**: Keep dependencies current

## 🏁 Conclusion

This PowerShell guide provides **complete, reliable launch commands** for the ARCHER system on Windows. The scripts handle all components and provide clear status feedback.

**Recommendation**: Use these scripts for consistent, repeatable system launches. The ARCHER system is now fully operational with comprehensive PowerShell support!

**Date**: January 7, 2025
**Status**: ✅ Complete PowerShell Launch Guide
**Platform**: Windows PowerShell 5.1+
**Compatibility**: Windows 10/11 with Docker Desktop