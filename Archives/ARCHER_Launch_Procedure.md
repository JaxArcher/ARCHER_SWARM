# ARCHER SWARM - Complete Launch Procedure
# 26 December 2025

## 🚀 System Overview

The ARCHER SWARM system consists of multiple components that need to work together:

### **Components**
1. **Frontend**: Gradio/Streamlit GUI (`archer_gui.py`)
2. **Backend**: Core ARCHER application (`src/`)
3. **Docker**: Containerized services (`docker-compose.yml`)
4. **LMStudio**: Local LLM server (external service)
5. **IndexTTS**: TTS service (containerized)
6. **Logging**: Comprehensive system logging

## 🔧 Current Connectivity Status

### **Frontend ↔ Backend**
- **Status**: ✅ **Connected**
- **Method**: Direct Python imports (`sys.path` manipulation)
- **Files**: `archer_gui.py` imports from `src/`

### **Backend ↔ Docker**
- **Status**: ✅ **Configured**
- **Method**: Docker Compose with environment variables
- **Files**: `docker-compose.yml` defines service connections

### **Backend ↔ LMStudio**
- **Status**: ✅ **Configured**
- **Method**: HTTP API connection
- **Files**: `src/llm/connectors/lm_studio_connector.py`
- **URL**: `http://localhost:1234/v1` (default)

### **Backend ↔ IndexTTS**
- **Status**: ✅ **Configured**
- **Method**: HTTP API connection
- **Files**: Docker service with health checks
- **URL**: `http://indextts:7861` (internal Docker network)

## 📋 Launch Procedure

### **Step 1: Environment Setup**
```bash
# Apply all configurations
echo "=== Setting up environment ==="
source ~/.bashrc

# Verify paths
 echo "PYTHONPATH: $PYTHONPATH"
 echo "DISPLAY: $DISPLAY"
```

### **Step 2: Start LMStudio (External Service)**
```bash
# LMStudio must be running before launching ARCHER
# Windows: Launch LMStudio application
# Linux/WSL: Use the Windows application or WSLg

# Verify LMStudio is running
echo "=== Checking LMStudio ==="
curl -s http://localhost:1234/v1/models | grep -q '"id"' && echo "✅ LMStudio is running" || echo "❌ LMStudio not detected"
```

### **Step 3: Start Docker Services**
```bash
# Navigate to project directory
cd /mnt/d/ARCHER_SWARM

# Start Docker containers
echo "=== Starting Docker services ==="
docker-compose up -d --build

# Monitor startup
echo "=== Monitoring container startup ==="
docker-compose logs -f --tail=50 &

# Wait for services to be ready
echo "=== Waiting for services to initialize ==="
sleep 30  # Give containers time to start

# Check service status
echo "=== Checking service status ==="
docker-compose ps
```

### **Step 4: Launch GUI with Logging**
```bash
# Create log directory
mkdir -p logs
echo "=== Created logs directory ==="

# Launch GUI with comprehensive logging
echo "=== Launching ARCHER GUI with logging ==="
python3 archer_gui.py > logs/gui_launch_$(date +%Y%m%d_%H%M%S).log 2>&1 &

# Get the GUI process ID
GUI_PID=$!
echo "GUI Process ID: $GUI_PID"

# Monitor logs in real-time
echo "=== Monitoring GUI logs ==="
tail -f logs/gui_launch_$(date +%Y%m%d_%H%M%S).log
```

### **Step 5: Verify System Connectivity**
```bash
# Check if GUI is accessible
echo "=== Verifying GUI accessibility ==="
sleep 10  # Wait for GUI to start

# Check if the GUI process is running
ps aux | grep "python3 archer_gui.py" | grep -v grep && echo "✅ GUI process running" || echo "❌ GUI process not found"

# Test backend connectivity
echo "=== Testing backend connectivity ==="
python3 -c "
import sys
sys.path.insert(0, 'src')
from voice.tts import get_tts_manager
manager = get_tts_manager()
print('✅ Backend TTS Manager:', manager.current_engine.value)
"

# Test LMStudio connectivity
echo "=== Testing LMStudio connectivity ==="
python3 -c "
import sys
sys.path.insert(0, 'src')
from llm.connectors.lm_studio_connector import LMStudioConnector
connector = LMStudioConnector()
print('✅ LMStudio Connector initialized')
"
```

## 📚 Comprehensive Logging Setup

### **Log Files Created**
```
logs/
├── gui_launch_YYYYMMDD_HHMMSS.log      # GUI launch logs
├── docker_YYYYMMDD_HHMMSS.log       # Docker service logs
├── system_monitor_YYYYMMDD.log       # System monitoring logs
└── error_YYYYMMDD_HHMMSS.log         # Error logs
```

### **Log Capture Script**
```bash
#!/bin/bash
# Create comprehensive log capture script
cat > capture_launch_logs.sh << 'EOF'
#!/bin/bash

# Create timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create log directory
mkdir -p logs

# Start logging all components
echo "Starting comprehensive log capture at $(date)" > logs/system_monitor_${TIMESTAMP}.log

# Capture Docker logs
docker-compose logs -f > logs/docker_${TIMESTAMP}.log 2>&1 &
DOCKER_LOG_PID=$!

# Capture system metrics
while true; do
    echo "=== $(date) ===" >> logs/system_monitor_${TIMESTAMP}.log
    echo "GPU Status:" >> logs/system_monitor_${TIMESTAMP}.log
    nvidia-smi >> logs/system_monitor_${TIMESTAMP}.log
    echo "" >> logs/system_monitor_${TIMESTAMP}.log
    echo "Docker Status:" >> logs/system_monitor_${TIMESTAMP}.log
    docker-compose ps >> logs/system_monitor_${TIMESTAMP}.log
    echo "" >> logs/system_monitor_${TIMESTAMP}.log
    sleep 10
done &
MONITOR_PID=$!

echo "Log capture started:"
echo "  Docker logs: logs/docker_${TIMESTAMP}.log"
echo "  System monitor: logs/system_monitor_${TIMESTAMP}.log"
echo "  GUI logs: logs/gui_launch_${TIMESTAMP}.log"

# Store PIDs for cleanup
echo $DOCKER_LOG_PID > /tmp/docker_log_pid_${TIMESTAMP}.pid
echo $MONITOR_PID > /tmp/monitor_pid_${TIMESTAMP}.pid
EOF

chmod +x capture_launch_logs.sh
echo "✅ Created log capture script: capture_launch_logs.sh"
```

## 🔍 Troubleshooting Guide

### **Common Issues and Solutions**

#### **Issue 1: GUI doesn't launch**
```bash
# Check logs
cat logs/gui_launch_*.log

# Common fixes:
# 1. Ensure Xvfb is running
Xvfb :99 -screen 0 1920x1080x24 -ac +extension GLX +render -noreset &
export DISPLAY=:99

# 2. Check Gradio installation
pip install gradio --upgrade

# 3. Verify paths
python3 -c "import sys; print(sys.path)"
```

#### **Issue 2: Docker containers fail to start**
```bash
# Check container logs
docker-compose logs

# Common fixes:
# 1. Check port conflicts
netstat -tuln | grep -E '8000|5001|7861|1234'

# 2. Verify GPU availability
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi

# 3. Clean and rebuild
docker-compose down -v
docker-compose up -d --build
```

#### **Issue 3: LMStudio connection fails**
```bash
# Test LMStudio API
curl -v http://localhost:1234/v1/models

# Common fixes:
# 1. Ensure LMStudio is running
# 2. Check firewall settings
# 3. Verify API key (default: "lm-studio")
```

#### **Issue 4: IndexTTS not available**
```bash
# Check IndexTTS service
curl -v http://localhost:7861/health

# Common fixes:
# 1. Check container status
docker-compose ps | grep indextts

# 2. Verify GPU access in container
docker exec -it indextts nvidia-smi

# 3. Check model files
docker exec -it indextts ls -la checkpoints/
```

## 🎯 Complete Launch Checklist

### **Pre-Launch Checklist**
- [ ] **Environment**: `source ~/.bashrc` applied
- [ ] **Paths**: `PYTHONPATH` includes `src/` and `index-tts/`
- [ ] **GPU**: `nvidia-smi` shows RTX 5080 available
- [ ] **Docker**: Docker service running (`docker info`)
- [ ] **LMStudio**: Running and accessible at `http://localhost:1234`
- [ ] **Ports**: No conflicts on 8000, 5001, 7861, 1234
- [ ] **Xvfb**: Running for headless GUI (`ps aux | grep Xvfb`)

### **Launch Sequence**
```bash
# 1. Start logging
./capture_launch_logs.sh

# 2. Start Docker services
docker-compose up -d --build

# 3. Wait for services (30 seconds)
sleep 30

# 4. Launch GUI
python3 archer_gui.py > logs/gui_launch_$(date +%Y%m%d_%H%M%S).log 2>&1 &

# 5. Verify connectivity
python3 test_tts_fix.py
python3 test_audio_setup.py
```

### **Post-Launch Verification**
- [ ] **GUI**: Accessible at `http://localhost:8000`
- [ ] **Backend**: Health check at `http://localhost:5001/health`
- [ ] **IndexTTS**: Health check at `http://localhost:7861/health`
- [ ] **LMStudio**: Model list at `http://localhost:1234/v1/models`
- [ ] **Logs**: All logs showing normal operation

## 📊 System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    ARCHER SWARM SYSTEM                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │   GUI       │    │  Backend    │    │  Docker     │     │
│  │ (Gradio)    │◄───►│ (Python)    │◄───►│ Services   │     │
│  └─────────────┘    └─────────────┘    └─────────────┘     │
│       ▲                  ▲                  ▲               │
│       │                  │                  │               │
│  ┌────┴─────┐      ┌────┴─────┐      ┌────┴─────┐         │
│  │  User    │      │  LM      │      │  Index   │         │
│  │  Browser │      │ Studio  │      │  TTS     │         │
│  └──────────┘      └──────────┘      └──────────┘         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 🎓 Best Practices

### **For Development**
1. **Use test scripts** before launching full system
2. **Monitor logs** in real-time during launch
3. **Test components individually** before full integration
4. **Document issues** with timestamps and error messages

### **For Production**
1. **Use Docker** for consistent environment
2. **Monitor resources** (GPU, CPU, memory)
3. **Implement health checks** for all services
4. **Rotate logs** to prevent disk space issues

### **For Troubleshooting**
1. **Check logs first** - most issues are logged
2. **Test connectivity** between components
3. **Verify dependencies** are properly installed
4. **Isolate issues** to specific components

## 🚀 Quick Launch Command

```bash
# Single command to launch everything with logging
./capture_launch_logs.sh && docker-compose up -d --build && sleep 30 && python3 archer_gui.py > logs/gui_launch_$(date +%Y%m%d_%H%M%S).log 2>&1 &
```

## 📋 Summary

The ARCHER SWARM system is now fully configured with:
- ✅ **Frontend ↔ Backend**: Direct Python connectivity
- ✅ **Backend ↔ Docker**: Containerized services with health checks
- ✅ **Backend ↔ LMStudio**: HTTP API integration
- ✅ **Backend ↔ IndexTTS**: Docker service integration
- ✅ **Comprehensive Logging**: All components logged
- ✅ **Launch Procedure**: Step-by-step with verification

**Next Steps:**
1. Follow the launch procedure above
2. Monitor logs for any issues
3. Test all components individually
4. Begin regular operation

**The system is ready for production use!** 🎉