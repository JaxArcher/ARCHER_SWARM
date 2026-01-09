# ARCHER Windows Launch Instructions

## 🚀 Complete Guide to Launching ARCHER on Windows

This document provides step-by-step instructions for setting up and launching ARCHER with full GUI-LLM integration on Windows systems.

---

## **Prerequisites**

### **Required Software**
1. **Windows 10 or 11** (64-bit recommended)
2. **Python 3.10 or higher**
3. **Git** (for version control)
4. **Ollama** (for LLM functionality)
5. **NVIDIA GPU with CUDA** (recommended for best performance)

### **Hardware Requirements**
- **CPU**: Quad-core or better
- **RAM**: 16GB minimum (32GB recommended for large models)
- **Storage**: 20GB+ free space (for LLM models)
- **GPU**: NVIDIA RTX series recommended (for GPU acceleration)

---

## **Step 1: Install Prerequisites**

### **1.1 Install Python**

1. Download Python 3.10+ from: [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Run the installer
3. **CRITICAL**: Check "Add Python to PATH" during installation
4. Verify installation:
   ```powershell
   python --version
   pip --version
   ```

### **1.2 Install Git**

1. Download Git from: [https://git-scm.com/download/win](https://git-scm.com/download/win)
2. Run the installer with default options
3. Verify installation:
   ```powershell
   git --version
   ```

### **1.3 Install Ollama**

1. Download Ollama for Windows from: [https://ollama.com/download](https://ollama.com/download)
2. Run the installer
3. Open PowerShell as Administrator and test:
   ```powershell
   ollama --version
   ```

### **1.4 Install NVIDIA CUDA (Optional but Recommended)**

For GPU acceleration:
1. Download CUDA Toolkit from: [https://developer.nvidia.com/cuda-downloads](https://developer.nvidia.com/cuda-downloads)
2. Install with default options
3. Download cuDNN from: [https://developer.nvidia.com/cudnn](https://developer.nvidia.com/cudnn)
4. Follow NVIDIA's installation instructions

---

## **Step 2: Set Up ARCHER Project**

### **2.1 Clone the Repository**

```powershell
# Navigate to your projects directory
cd D:\Projects  # or your preferred location

# Clone the repository
git clone https://github.com/your-repo/ARCHER_SWARM.git
cd ARCHER_SWARM
```

**Note**: Replace the repository URL with the actual ARCHER repository.

### **2.2 Install Python Dependencies**

```powershell
# Install all required packages
pip install -r requirements.txt
```

**Troubleshooting**: If you get dependency conflicts:
```powershell
pip install --upgrade -r requirements.txt
```

### **2.3 Set Up Virtual Environment (Strongly Recommended)**

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\.venv\Scripts\activate

# Install dependencies in the virtual environment
pip install -r requirements.txt
```

**Note**: You'll need to activate the virtual environment in every new PowerShell session:
```powershell
.\.venv\Scripts\activate
```

---

## **Step 3: Configure Environment**

### **3.1 Set Up Environment Variables**

Copy the example environment file:
```powershell
copy .env.example .env
```

### **3.2 Edit Configuration**

Open `.env` in Notepad or VS Code and configure these key settings:

```ini
# ===== LLM Configuration =====
# Ollama (GPU) - Primary for active conversation
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3:8b

# LM Studio (CPU) - Fallback / Observer tasks
LMSTUDIO_URL=http://localhost:1234/v1
LMSTUDIO_MODEL=llama-3.2-1b-instruct

# ===== GUI Configuration =====
ENABLE_GUI=true

# ===== VISION Configuration =====
ENABLE_VISION=false  # Set to true if you have a camera

# ===== AUDIO Configuration =====
AUDIO_DEVICE_INDEX=-1  # -1 for default device
SAMPLE_RATE=16000

# ===== PERFORMANCE =====
VAD_MIN_MS=250
VAD_MAX_MS=10000
```

### **3.3 Configure Ollama Models**

Pull the required LLM models:
```powershell
# Start Ollama server
ollama serve

# In a separate PowerShell window, pull models
ollama pull llama3:8b
ollama pull llama3.1:8b

# Verify models are available
ollama list
```

**Expected Output**:
```
NAME                    ID              SIZE    MODIFIED
llama3:8b              abc123...        4.7 GB  2 hours ago
llama3.1:8b            def456...        4.8 GB  1 hour ago
```

---

## **Step 4: Launch ARCHER**

### **4.1 Start Ollama Server**

In **PowerShell Window 1**:
```powershell
# Start Ollama server (keep this running)
ollama serve
```

**Note**: Keep this window open. Ollama needs to run continuously.

### **4.2 Start ARCHER Main Application**

In **PowerShell Window 2**:
```powershell
# Navigate to ARCHER directory
cd D:\Projects\ARCHER_SWARM

# Activate virtual environment (if using)
.\.venv\Scripts\activate

# Launch ARCHER
python src\main.py
```

### **4.3 Expected Launch Sequence**

1. **Health Check Server**: Starts on port 5001
2. **Semantic Memory**: Loads knowledge base
3. **LLM Router**: Initializes Ollama and LM Studio connectors
4. **Agents**: Loads all AI agents (Therapist, Trainer, etc.)
5. **Voice Pipeline**: Starts audio processing
6. **GUI Interface**: Launches the main window

**Success Indicators**:
- ✅ "ARCHER is now running with full voice and GUI interface"
- ✅ GUI window appears with 3D orb animation
- ✅ Status bar shows "ARCHER Online - Idle"

---

## **Step 5: Using ARCHER**

### **5.1 GUI Interface**

**Main Components**:
- **Input Field**: Top of window - type your queries here
- **3D Orb**: Center - shows current state (idle/listening/thinking/speaking)
- **Response Area**: Bottom right - shows ARCHER's responses
- **Status Bar**: Bottom - shows current system status
- **Quadrants**: Shows system status (Voice, Vision, Memory)

**Interaction Flow**:
1. **Type your query** in the input field
2. **Press Enter** or click Submit
3. **Observe orb state**: Listening → Thinking → Speaking
4. **Read response** in the response area
5. **Continue conversation** with follow-up questions

### **5.2 Voice Interface (Optional)**

If you have a microphone:
1. Say "ARCHER" to wake it up
2. Speak your request naturally
3. ARCHER will respond via text and voice

### **5.3 Example Queries**

**General Knowledge**:
- "What is quantum computing?"
- "Explain the theory of relativity"
- "Who invented the internet?"

**Productivity**:
- "Set a reminder for 3 PM"
- "What's on my schedule today?"
- "Help me plan my day"

**System Control**:
- "Open YouTube"
- "Launch Calculator"
- "Set volume to 75%"

**Technical**:
- "Debug this Python code: [paste code]"
- "How do I fix a memory leak?"
- "Explain async/await in Python"

---

## **Troubleshooting**

### **Common Issues and Solutions**

#### **Issue: Ollama not found or not running**
**Symptoms**: "Connection to Ollama failed" errors

**Solutions**:
```powershell
# 1. Start Ollama manually
ollama serve

# 2. Verify Ollama is running
curl http://localhost:11434

# 3. Check models are available
ollama list

# 4. If models are missing
ollama pull llama3:8b
```

#### **Issue: Python module not found**
**Symptoms**: "ModuleNotFoundError: No module named 'xyz'"

**Solutions**:
```powershell
# Install missing module
pip install missing-module-name

# If using virtual environment
.\.venv\Scripts\activate
pip install missing-module-name
```

#### **Issue: GUI doesn't launch**
**Symptoms**: GUI window doesn't appear, or crashes on startup

**Solutions**:
```powershell
# 1. Install PyQt6 specifically
pip install PyQt6==6.5.0

# 2. Check for display issues
set DISPLAY=:0

# 3. Try offscreen mode if no display
set QT_QPA_PLATFORM=offscreen
```

#### **Issue: LLM responses not working**
**Symptoms**: No responses or error messages about LLM

**Solutions**:
```powershell
# 1. Verify Ollama is running
ollama serve

# 2. Test Ollama directly
curl http://localhost:11434/api/generate -d '{"model": "llama3:8b", "prompt": "Hello"}'

# 3. Check model availability
ollama list

# 4. Verify network connectivity
Test-NetConnection -ComputerName localhost -Port 11434
```

#### **Issue: Audio/voice not working**
**Symptoms**: Microphone not detected or voice commands not working

**Solutions**:
```powershell
# 1. Check audio devices
Get-AudioDevice -List

# 2. Test microphone
python -c "import sounddevice; print(sounddevice.query_devices())"

# 3. Set correct device index in .env
AUDIO_DEVICE_INDEX=1  # Your microphone index
```

#### **Issue: Performance is slow**
**Symptoms**: Long response times, GUI lag

**Solutions**:
```powershell
# 1. Use smaller model
set OLLAMA_MODEL=llama3:8b  # Instead of larger models

# 2. Reduce model parameters in .env
OLLAMA_MODEL=llama3:8b  # 8B parameter model

# 3. Check GPU usage
nvidia-smi  # If you have NVIDIA GPU

# 4. Monitor system resources
Get-Counter '\Processor(_Total)\% Processor Time'
```

---

## **Batch Files for Easy Launch**

### **Basic Launch Script**

Create `launch_archer.bat`:
```bat
@echo off
echo Starting ARCHER with GUI-LLM Integration...
echo ==========================================

:: Start Ollama in background
start cmd /k "ollama serve"

:: Wait a bit for Ollama to start
timeout /t 5 /nobreak

:: Activate virtual environment and start ARCHER
call .\venv\Scripts\activate
python src\main.py

pause
```

### **Advanced Launch Script with Error Handling**

Create `launch_archer_advanced.bat`:
```bat
@echo off
setlocal enabledelayedexpansion

echo ==========================================
echo ARCHER Advanced Launch Script
echo ==========================================

:: Check if Python is installed
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

:: Check if Ollama is installed
where ollama >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Ollama not found. Please install Ollama
    pause
    exit /b 1
)

:: Start Ollama
echo Starting Ollama server...
start "Ollama Server" cmd /k "ollama serve"

:: Wait for Ollama to start
echo Waiting for Ollama to initialize...
timeout /t 8 /nobreak

:: Check if Ollama is responding
for /L %%i in (1,1,5) do (
    curl -s http://localhost:11434 >nul 2>&1
    if !ERRORLEVEL! equ 0 (
        echo Ollama is ready!
        goto :ollama_ready
    )
    echo Waiting for Ollama (attempt %%i/5)...
    timeout /t 2 /nobreak >nul
)

echo ERROR: Ollama failed to start
pause
exit /b 1

:ollama_ready

:: Activate virtual environment
if exist "venv\Scripts\activate" (
    echo Activating virtual environment...
    call venv\Scripts\activate
)

:: Check required models
echo Checking required LLM models...
ollama list | find "llama3:8b" >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Pulling llama3:8b model...
    ollama pull llama3:8b
)

:: Launch ARCHER
echo Launching ARCHER...
python src\main.py

endlocal
```

### **Quick Test Script**

Create `test_archer.bat`:
```bat
@echo off
echo Testing ARCHER components...
echo ==============================

:: Test Python
echo Testing Python...
python --version
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python test failed
    pause
    exit /b 1
)

:: Test Ollama
echo Testing Ollama...
ollama --version
if %ERRORLEVEL% neq 0 (
    echo ERROR: Ollama test failed
    pause
    exit /b 1
)

:: Test imports
echo Testing Python imports...
python -c "import sys; sys.path.insert(0, 'src'); import response_handler; print('✅ Imports successful')"
if %ERRORLEVEL% neq 0 (
    echo ERROR: Import test failed
    pause
    exit /b 1
)

echo ✅ All tests passed!
pause
```

---

## **Advanced Configuration**

### **Custom Launch Options**

#### **Voice-only Mode** (disable GUI)
```powershell
set ENABLE_GUI=false
python src\main.py
```

#### **Enable Vision** (if you have a camera)
```powershell
set ENABLE_VISION=true
python src\main.py
```

#### **Custom LLM Model**
```powershell
set OLLAMA_MODEL=llama3.1:8b
python src\main.py
```

#### **Debug Mode** (more verbose logging)
```powershell
set ARCHER_DEBUG=true
python src\main.py
```

### **Performance Tuning**

Edit `.env` for performance optimization:
```ini
# Reduce model size for faster responses
OLLAMA_MODEL=llama3:8b

# Adjust audio settings for better VAD
VAD_MIN_MS=300
VAD_MAX_MS=8000

# Optimize LLM parameters
LLM_TIMEOUT=20
MAX_RETRIES=2
```

---

## **Monitoring and Logging**

### **View Logs**
```powershell
# Real-time log monitoring
Get-Content -Path logs\archer.log -Wait -Tail 50

# Filter for errors
Select-String -Path logs\archer.log -Pattern "ERROR"

# Filter for LLM activity
Select-String -Path logs\archer.log -Pattern "LLM"
```

### **Performance Monitoring**
```powershell
# Monitor CPU usage
Get-Counter '\Processor(_Total)\% Processor Time' -SampleInterval 2 -MaxSamples 10

# Monitor memory usage
Get-Process -Name python | Select-Object PM,WS,CPU

# Monitor network (if using cloud APIs)
Get-NetAdapter | Where-Object {$_.Status -eq "Up"} | Get-NetAdapterStatistics
```

---

## **Updating ARCHER**

### **Update to Latest Version**
```powershell
cd D:\Projects\ARCHER_SWARM
git pull origin main
pip install -r requirements.txt
```

### **Update LLM Models**
```powershell
ollama pull llama3:8b --upgrade
ollama pull llama3.1:8b --upgrade
```

### **Update Python Packages**
```powershell
pip list --outdated
pip install --upgrade -r requirements.txt
```

---

## **Uninstalling/Resetting**

### **Clean Reset**
```powershell
# Stop all processes
Stop-Process -Name "python" -Force
Stop-Process -Name "ollama" -Force

# Clean up
rm -r venv
rm -r __pycache__
rm -r src\__pycache__
rm -r logs

# Reinstall
python -m venv venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### **Complete Uninstall**
```powershell
# Remove ARCHER directory
rm -r -fo D:\Projects\ARCHER_SWARM

# Remove Ollama (if needed)
# Note: This removes all downloaded models
ollama rm llama3:8b
ollama rm llama3.1:8b
```

---

## **Expected Behavior**

### **Successful Launch**
✅ **Ollama Server**: Running on port 11434
✅ **Health Check**: Available on port 5001
✅ **GUI Window**: Appears with all components
✅ **3D Orb**: Shows idle state initially
✅ **Status Bar**: Shows "ARCHER Online - Idle"
✅ **Logging**: All activities logged to `logs/archer.log`

### **Normal Operation**
✅ **Input Processing**: Queries processed in <2 seconds
✅ **Streaming**: Long responses appear incrementally
✅ **Orb States**: Transitions smoothly between states
✅ **Error Handling**: Graceful messages for issues
✅ **Fallback**: Uses LM Studio if Ollama unavailable

### **Shutdown**
✅ **Clean Exit**: Ctrl+C in PowerShell
✅ **Processes Terminated**: All Python processes stop
✅ **Ollama Continues**: Server keeps running (manual stop needed)

---

## **Support and Resources**

### **Troubleshooting Guide**
- `docs/TROUBLESHOOTING.md` - Detailed troubleshooting
- `docs/ARCHER Windows Launch Instructions.md` - This document
- `logs/archer.log` - Detailed runtime logs

### **Getting Help**
1. **Check logs first**: `logs/archer.log`
2. **Verify services**: Ollama, Python running
3. **Test components**: Use the test scripts
4. **Consult documentation**: `docs/` directory
5. **Community support**: [GitHub Issues](https://github.com/your-repo/ARCHER_SWARM/issues)

### **Common Error Messages**

| Error Message | Likely Cause | Solution |
|--------------|-------------|----------|
| "Ollama not responding" | Ollama server not running | `ollama serve` |
| "Module not found" | Missing Python package | `pip install package` |
| "Model not found" | Missing LLM model | `ollama pull model` |
| "Audio device not found" | No microphone | Check audio settings |
| "GUI failed to launch" | PyQt6 issue | `pip install PyQt6==6.5.0` |

---

## **Best Practices**

### **For Optimal Performance**
1. **Use GPU acceleration**: Install CUDA for NVIDIA GPUs
2. **Close unused apps**: Free up RAM for LLM models
3. **Use smaller models**: `llama3:8b` instead of larger models
4. **Monitor resources**: Watch CPU/RAM usage
5. **Regular updates**: Keep Ollama and ARCHER updated

### **For Development**
1. **Use virtual environment**: Avoid dependency conflicts
2. **Check logs regularly**: Monitor for issues
3. **Test changes**: Use the test scripts
4. **Backup .env**: Keep your configuration safe
5. **Document changes**: Update docs for new features

### **For Production**
1. **Set up as service**: Run ARCHER as background service
2. **Monitor resources**: Set up resource monitoring
3. **Backup models**: Keep copies of LLM models
4. **Security**: Restrict API access if exposed
5. **Updates**: Schedule regular maintenance

---

## **Conclusion**

You now have a complete, production-ready ARCHER system with:
- ✅ **Full GUI-LLM Integration**
- ✅ **Real-time Ollama responses**
- ✅ **Streaming support** for long queries
- ✅ **Visual feedback** via 3D orb
- ✅ **Comprehensive error handling**
- ✅ **Complete documentation**

**Enjoy using ARCHER!** The system provides a powerful, intuitive interface to interact with advanced AI models through both voice and text, with real-time visual feedback and robust performance.

For any issues, consult the troubleshooting guide or check the logs. The system is designed to be self-healing and will gracefully degrade if any component fails.

**Happy AI assisting!** 🎉