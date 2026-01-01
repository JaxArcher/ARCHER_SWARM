# ARCHER Status Verification Script (Windows PowerShell)
# Run this to check current project state

Write-Host "=== ARCHER Status Verification ===" -ForegroundColor Cyan
Write-Host ""

# 1. Docker Status
Write-Host "1. Checking Docker..." -ForegroundColor Yellow
try {
    $dockerRunning = docker ps 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   Docker is running" -ForegroundColor Green
        
        # Check for TTS containers
        $ttsContainers = docker ps --format "{{.Names}}" | Select-String -Pattern "tts|chatterbox|f5"
        if ($ttsContainers) {
            Write-Host "   ✅ TTS containers found:" -ForegroundColor Green
            $ttsContainers | ForEach-Object { Write-Host "      - $_" }
        } else {
            Write-Host "   ❌ No TTS containers running" -ForegroundColor Red
        }
        
        # Check for other ARCHER containers
        Write-Host ""
        Write-Host "   All running containers:" -ForegroundColor Cyan
        docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"
    } else {
        Write-Host "   ❌ Docker is NOT running" -ForegroundColor Red
        Write-Host "   Start Docker Desktop and try again" -ForegroundColor Yellow
    }
} catch {
    Write-Host "   ❌ Docker error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""

# 2. Orchestrator Check
Write-Host "2. Checking Orchestrator..." -ForegroundColor Yellow
if (Test-Path "backend\orchestrator.py") {
    Write-Host "   ✅ backend\orchestrator.py exists" -ForegroundColor Green
    
    # Try to import (assuming Python env is activated)
    try {
        $importTest = python -c "import sys; sys.path.insert(0, '.'); from backend.orchestrator import *; print('OK')" 2>&1
        if ($importTest -like "*OK*") {
            Write-Host "   ✅ Orchestrator can be imported" -ForegroundColor Green
        } else {
            Write-Host "   ⚠️  Orchestrator exists but has import errors:" -ForegroundColor Yellow
            Write-Host "      $importTest"
        }
    } catch {
        Write-Host "   ⚠️  Could not test import (venv not activated?)" -ForegroundColor Yellow
    }
} else {
    Write-Host "   ❌ backend\orchestrator.py NOT found" -ForegroundColor Red
}

Write-Host ""

# 3. Check for key files
Write-Host "3. Checking Key Files..." -ForegroundColor Yellow
$keyFiles = @(
    "backend\orchestrator.py",
    "backend\agents\trainer_agent.py",
    "backend\agents\therapist_agent.py",
    "backend\agents\assistant_agent.py",
    "docker-compose.yml",
    "src\main.py",
    "archer_gui.py"
)

foreach ($file in $keyFiles) {
    if (Test-Path $file) {
        Write-Host "   ✅ $file" -ForegroundColor Green
    } else {
        Write-Host "   ❌ $file (missing)" -ForegroundColor Red
    }
}

Write-Host ""

# 4. Search for ModelSwapManager
Write-Host "4. Searching for ModelSwapManager..." -ForegroundColor Yellow
$modelSwapFiles = Get-ChildItem -Recurse -Filter "*.py" | Select-String -Pattern "ModelSwapManager" -List
if ($modelSwapFiles) {
    Write-Host "   ✅ Found ModelSwapManager in:" -ForegroundColor Green
    $modelSwapFiles | ForEach-Object { Write-Host "      - $($_.Path)" }
} else {
    Write-Host "   ❌ ModelSwapManager not found in any .py files" -ForegroundColor Red
}

Write-Host ""

# 5. Count TODOs
Write-Host "5. Counting TODOs/FIXMEs/HACKs..." -ForegroundColor Yellow
$todoFiles = Get-ChildItem -Recurse -Filter "*.py" | Select-String -Pattern "TODO|FIXME|HACK" -AllMatches
$todoCount = ($todoFiles | Measure-Object).Count
Write-Host "   Found $todoCount instances" -ForegroundColor $(if ($todoCount -gt 50) { "Red" } elseif ($todoCount -gt 20) { "Yellow" } else { "Green" })

if ($todoCount -gt 0 -and $todoCount -lt 30) {
    Write-Host ""
    Write-Host "   First 10 TODOs:" -ForegroundColor Cyan
    $todoFiles | Select-Object -First 10 | ForEach-Object {
        $relativePath = $_.Path -replace [regex]::Escape((Get-Location).Path), "."
        Write-Host "      $relativePath : $($_.Line.Trim())" -ForegroundColor Gray
    }
}

Write-Host ""

# 6. Check TTS Service
Write-Host "6. Checking TTS Service..." -ForegroundColor Yellow
if (Test-Path "src\voice\tts_service.py") {
    Write-Host "   ✅ src\voice\tts_service.py exists" -ForegroundColor Green
} elseif (Test-Path "tts_service.py") {
    Write-Host "   ✅ tts_service.py exists (root)" -ForegroundColor Green
} else {
    Write-Host "   ❌ tts_service.py not found" -ForegroundColor Red
}

Write-Host ""

# 7. Check docker-compose.yml for TTS services
Write-Host "7. Checking docker-compose.yml for TTS..." -ForegroundColor Yellow
if (Test-Path "docker-compose.yml") {
    $dockerCompose = Get-Content "docker-compose.yml" -Raw
    
    if ($dockerCompose -match "tts|chatterbox|f5-tts") {
        Write-Host "   ✅ TTS service defined in docker-compose.yml" -ForegroundColor Green
        
        # Extract TTS service names
        $services = [regex]::Matches($dockerCompose, '(?m)^\s+([a-z-]+):\s*$') | 
                    Where-Object { $_.Groups[1].Value -match "tts|chatterbox|f5" } |
                    ForEach-Object { $_.Groups[1].Value }
        
        if ($services) {
            Write-Host "      Services found:" -ForegroundColor Cyan
            $services | ForEach-Object { Write-Host "         - $_" }
        }
    } else {
        Write-Host "   ❌ No TTS services in docker-compose.yml" -ForegroundColor Red
    }
} else {
    Write-Host "   ❌ docker-compose.yml not found" -ForegroundColor Red
}

Write-Host ""

# 8. Python Environment Check
Write-Host "8. Checking Python Environment..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   Python: $pythonVersion" -ForegroundColor Green
    
    # Check if in venv
    $venvActive = $env:VIRTUAL_ENV
    if ($venvActive) {
        Write-Host "   ✅ Virtual environment active: $venvActive" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  No virtual environment detected" -ForegroundColor Yellow
        Write-Host "      Consider activating venv before running ARCHER" -ForegroundColor Gray
    }
} catch {
    Write-Host "   ❌ Python not found or not in PATH" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== Verification Complete ===" -ForegroundColor Cyan
Write-Host ""

# Summary
Write-Host "SUMMARY:" -ForegroundColor Cyan
Write-Host "--------" 
Write-Host "Docker Running:      $(if ($dockerRunning -and $LASTEXITCODE -eq 0) { '✅ Yes' } else { '❌ No' })"
Write-Host "TTS Containers:      $(if ($ttsContainers) { '✅ Running' } else { '❌ Not Running' })"
Write-Host "Orchestrator File:   $(if (Test-Path 'backend\orchestrator.py') { '✅ Exists' } else { '❌ Missing' })"
Write-Host "ModelSwapManager:    $(if ($modelSwapFiles) { '✅ Found' } else { '❌ Not Found' })"
Write-Host "TODOs Found:         $todoCount"
Write-Host ""
Write-Host "Run with: .\verify-archer-status.ps1" -ForegroundColor Gray
