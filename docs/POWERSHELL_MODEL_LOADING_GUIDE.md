# 🚀 PowerShell Ollama Model Loading Guide

## Complete Step-by-Step Instructions for Windows PowerShell

---

## 📋 Prerequisites

- **Ollama Server**: Must be running (`docker ps` should show `ollama_server`)
- **Internet Connection**: Required for model download
- **Disk Space**: At least 4-8GB free for models
- **PowerShell**: Run as Administrator for best results

---

## 🎯 Step 1: Verify Ollama is Running

```powershell
# Check if Ollama container is running
docker ps | Where-Object { $_ -match "ollama" }

# If not running, start it
docker start ollama_server

# Verify Ollama API is accessible
Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get
```

**Expected Output**: `{"models":[]}` (empty array means no models loaded yet)

---

## 🤖 Step 2: Load a Model into Ollama

### Option A: Using the Batch File (Easiest)

```powershell
# Navigate to ARCHER directory
cd D:\ARCHER_SWARM

# Run the model loader batch file
.\PULL_OLLAMA_MODEL.bat

# Follow the prompts to select a model
```

### Option B: Direct PowerShell Command

```powershell
# Set the model you want to load
$modelName = "llama3"  # Change to mistral, qwen, phi3, etc.

# Pull the model (this may take 5-15 minutes)
$url = "http://localhost:11434/api/pull"
$payload = @{
    name = $modelName
} | ConvertTo-Json

Write-Host "Pulling model: $modelName"
Write-Host "This may take several minutes..."

try {
    $response = Invoke-RestMethod -Uri $url -Method Post -Body $payload -ContentType "application/json"
    Write-Host "✅ Model pull request successful!"
    Write-Host "Download is in progress..."
} catch {
    Write-Host "❌ Error: $_"
    Write-Host "Check Ollama logs with: docker logs ollama_server"
}
```

### Option C: Using curl in PowerShell

```powershell
# Using curl (if available)
curl -X POST http://localhost:11434/api/pull -d '{"name": "llama3"}' -H "Content-Type: application/json"
```

---

## 🔍 Step 3: Monitor Download Progress

### Check Ollama Logs

```powershell
# View real-time logs
docker logs -f ollama_server

# View last 100 lines
docker logs --tail 100 ollama_server
```

### Check Model Status

```powershell
# Check available models (run periodically)
while ($true) {
    try {
        $models = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get
        $modelList = $models.models | ForEach-Object { $_.name }
        
        Write-Host "Available models: $($modelList -join ', ')"
        
        if ($modelList.Count -gt 0) {
            Write-Host "🎉 Model loaded successfully!"
            break
        }
    } catch {
        Write-Host "Waiting for model..."
    }
    
    Start-Sleep -Seconds 10
}
```

---

## ✅ Step 4: Verify Model is Loaded

```powershell
# Check loaded models
$models = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get
$models.models | ForEach-Object { 
    Write-Host "Model: $($_.name)"
    Write-Host "Size: $($_.size) bytes"
    Write-Host "Modified: $($_.modified_at)"
    Write-Host "---"
}
```

**Expected Output**: Shows your model with size and timestamp

---

## 🧪 Step 5: Test the Model

```powershell
# Test basic generation
$testPayload = @{
    model = "llama3"  # Use your model name
    prompt = "Hello, how are you?"
    stream = $false
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "http://localhost:11434/api/generate" -Method Post -Body $testPayload -ContentType "application/json"
    Write-Host "✅ Generation successful!"
    Write-Host "Response: $($response.response)"
    Write-Host "Tokens: $($response.eval_count)"
} catch {
    Write-Host "❌ Generation failed: $_"
}
```

---

## 🎉 Step 6: Launch ARCHER with Working LLM

```powershell
# Navigate to ARCHER directory
cd D:\ARCHER_SWARM

# Activate virtual environment
.\.venv-windows\Scripts\Activate.ps1

# Launch ARCHER GUI
python gui_main.py

# Or launch specific GUI
python archer_desktop_gui.py
```

---

## 📚 Available Models and Recommendations

### Popular Models

| Model Name | Size | Description | Best For |
|------------|------|-------------|----------|
| `llama3` | ~4GB | Meta's latest model | General use, conversation |
| `llama3.1:8b` | ~8GB | Larger Llama 3 | Complex tasks |
| `mistral:7b` | ~7GB | Mistral AI model | Coding, reasoning |
| `qwen:7b` | ~7GB | Alibaba's model | Multilingual tasks |
| `phi3` | ~2GB | Microsoft's small model | Quick testing |
| `tinyllama` | ~1GB | Very small model | Fast responses |

### Recommendation

```powershell
# For best balance of quality and speed
$recommendedModel = "llama3"

# For coding tasks
$codingModel = "mistral:7b"

# For quick testing
$quickModel = "phi3"
```

---

## ⏱️ Expected Download Times

| Model | Size | Download Time (Estimate) |
|-------|------|--------------------------|
| `phi3` | 2GB | 1-3 minutes |
| `llama3` | 4GB | 3-8 minutes |
| `mistral:7b` | 7GB | 8-15 minutes |
| `llama3.1:8b` | 8GB | 10-20 minutes |

**Note**: Times depend on your internet speed

---

## 🆘 Troubleshooting

### Model Pull Fails

```powershell
# Check Ollama container status
docker ps -a | Where-Object { $_ -match "ollama" }

# Restart Ollama if needed
docker restart ollama_server

# Check disk space
Get-PSDrive | Select-Object Name, Used, Free

# Check Ollama logs
docker logs ollama_server
```

### Slow Download

```powershell
# Try a smaller model first
curl -X POST http://localhost:11434/api/pull -d '{"name": "phi3"}' -H "Content-Type: application/json"

# Check internet speed
Test-NetConnection -ComputerName google.com -InformationLevel Detailed
```

### 422 Error Persists

```powershell
# Verify model is actually loaded
Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get

# Test with exact model name
$models = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get
$firstModel = $models.models[0].name

# Use the exact model name in your request
$payload = @{
    model = $firstModel
    prompt = "test"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:11434/api/generate" -Method Post -Body $payload -ContentType "application/json"
```

---

## 🎯 Success Checklist

- [ ] Ollama server is running (`docker ps`)
- [ ] Model appears in `http://localhost:11434/api/tags`
- [ ] Generation test works (`/api/generate`)
- [ ] ARCHER GUI launches without 422 errors
- [ ] LLM responses appear in GUI

---

## 📋 Complete PowerShell Session Example

```powershell
# Start fresh PowerShell session
cd D:\ARCHER_SWARM

# Check Ollama status
Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get

# Pull llama3 model
curl -X POST http://localhost:11434/api/pull -d '{"name": "llama3"}' -H "Content-Type: application/json"

# Wait for download (check periodically)
Start-Sleep -Seconds 300  # Wait 5 minutes

# Verify model loaded
Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get

# Test generation
$payload = '{"model": "llama3", "prompt": "Hello from ARCHER!"}'
Invoke-RestMethod -Uri "http://localhost:11434/api/generate" -Method Post -Body $payload -ContentType "application/json"

# Launch ARCHER
.\.venv-windows\Scripts\Activate.ps1
python gui_main.py
```

---

## 🎉 Final Notes

**Congratulations!** You've successfully loaded a model into Ollama. Your ARCHER system should now be fully functional with:

- ✅ **GUI**: Working interface
- ✅ **Audio**: TTS playback working
- ✅ **LLM**: Model loaded and responding
- ✅ **Integration**: All components connected

**Next Steps**:
1. Test different models
2. Experiment with generation parameters
3. Enjoy your fully functional ARCHER system!

---

**Need more help?** Run the troubleshooting script:
```powershell
python FIX_LLM_CONNECTION.py
```

Or check the comprehensive guide:
```powershell
notepad POWERSHELL_MODEL_LOADING_GUIDE.md
```