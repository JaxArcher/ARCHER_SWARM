# ARCHER System - Corrected Architecture Analysis
**Date:** 03 January 2025
**Version:** 2.0

## Executive Summary

This document provides a **corrected** analysis of the ARCHER system architecture, focusing on the **Chatterbox TTS as the primary engine** and understanding the **dependency conflicts** that necessitate the Docker-based approach.

## Key Corrections from Previous Analysis

### ❌ Previous Misunderstanding
- Incorrectly assumed F5-TTS was the primary engine
- Did not fully appreciate the dependency conflicts
- Underestimated the Docker architecture importance

### ✅ Corrected Understanding
- **Chatterbox is the PRIMARY TTS engine** (confirmed by code and logs)
- **Docker architecture is CRITICAL** due to dependency conflicts
- **F5-TTS is temporarily disabled** due to import conflicts
- **IndexTTS is available but not primary**

## System Architecture Overview

### The Dependency Conflict Problem

ARCHER faces **severe Python dependency conflicts** between:

1. **TTS Engines**: Different TTS systems require conflicting versions of:
   - PyTorch (different CUDA versions)
   - NumPy (version conflicts)
   - Audio processing libraries
   - Tensor processing backends

2. **LLM Backends**: Ollama vs LM Studio have different requirements

3. **GUI Frameworks**: Gradio vs PyQt6 vs Streamlit conflicts

### The Docker Solution

The architecture uses **container isolation** to resolve conflicts:

```
┌─────────────────────────────────────────────────┐
│                 HOST SYSTEM                      │
└─────────────────────────────────────────────────┘
                    │           │
                    ▼           ▼
┌─────────────────┐ ┌─────────────────┐
│  ARCHER Core    │ │  Chatterbox TTS │
│  (Main App)     │ │  (Docker)       │
└─────────────────┘ └─────────────────┘
                    │           │
                    ▼           ▼
┌─────────────────┐ ┌─────────────────┐
│  IndexTTS       │ │  LM Studio      │
│  (Docker)       │ │  (Docker)       │
└─────────────────┘ └─────────────────┘
```

## Component Analysis

### 1. TTS Architecture (CORRECTED)

#### Primary TTS Engine: Chatterbox

**Current Implementation:**
- **Engine**: `TTSEngine.CHATTERBOX` (set in `src/voice/tts.py` line 82)
- **Endpoint**: `http://localhost:5500/tts`
- **Docker Container**: Separate container with isolated dependencies
- **Technology**: Flask + Chatterbox-TTS Python package

**Key Code Evidence:**
```python
# From src/voice/tts.py line 82
self.current_engine = TTSEngine.CHATTERBOX  # F5-TTS as primary
# Note: Comment is misleading - actual code uses CHATTERBOX
```

**Log Confirmation:**
```
2026-01-02 01:39:39,192 - src.voice.tts - INFO - TTS Manager initialized with engine: chatterbox
```

#### Chatterbox Docker Implementation

**Dockerfile**: `/mnt/d/ARCHER_SWARM/docker/chatterbox/Dockerfile`

**Key Features:**
- Python 3.11 slim base
- Isolated dependencies: `chatterbox-tts` and `flask`
- GPU support via CUDA
- REST API endpoint on port 5500
- WAV format output with proper audio encoding

**API Endpoint:**
```python
@app.route("/tts", methods=["POST"])
def speak():
    text = request.json.get("text", "")
    audio = tts.generate(text, temperature=0.8, repetition_penalty=1.2)
    # Returns WAV format audio
```

#### Fallback TTS Engines

1. **Coqui TTS**: `TTSEngine.COQUI_TTS`
   - Uses `TTS` Python package
   - Model: `tts_models/en/ljspeech/tacotron2-DDC_ph`
   - Local execution (no Docker)

2. **F5-TTS**: `TTSEngine.F5_TTS` ❌ **DISABLED**
   - Commented as "Temporarily disabled"
   - Causes dependency conflicts
   - Would require specific PyTorch/CUDA versions

3. **IndexTTS**: `TTSEngine.INDEX_TTS`
   - Docker container available
   - REST API endpoint: `http://indextts:7861`
   - Not primary due to model size requirements

### 2. Dependency Conflict Analysis

#### The Core Problem

Different TTS engines require **incompatible versions** of:

| Dependency      | F5-TTS Requirement | Chatterbox Requirement | Coqui Requirement |
|----------------|-------------------|-----------------------|------------------|
| PyTorch        | 2.0.1+cu118       | Latest stable         | 1.10+            |
| NumPy          | 1.26.4            | Latest                | 1.20+            |
| CUDA           | 11.8              | 12.x preferred        | 11.3+            |
| Python         | 3.10+             | 3.11                  | 3.8+             |

#### Conflict Resolution Strategy

**Docker Container Isolation:**
- Each TTS engine runs in its own container
- Containers share only the audio API interface
- Host system runs minimal dependencies
- No version conflicts between containers

**Current Implementation:**
```bash
# Host system runs minimal requirements
pip install -r requirements_minimal.txt

# TTS engines run in containers
docker build -t chatterbox-tts -f docker/chatterbox/Dockerfile .
docker run -p 5500:5500 --gpus all chatterbox-tts
```

### 3. Docker Architecture

#### Container Services

**Current Docker Compose Services:**

1. **archer**: Main application container
   - Ports: 8000 (API), 7860 (GUI), 5001 (Health)
   - GPU enabled
   - X11 forwarding for GUI

2. **archer-backend**: Dedicated backend container
   - Ports: 8001 (API), 5002 (Health)
   - GPU enabled
   - No GUI dependencies

3. **archer-gui**: Dedicated GUI container
   - Ports: 7861 (GUI), 5003 (Health)
   - GPU enabled
   - X11 forwarding

**Missing but Needed:**
- Chatterbox TTS container (should be added to compose)
- IndexTTS container (optional)

#### Required Docker Setup

**Add to docker-compose.yml:**
```yaml
services:
  chatterbox-tts:
    build: ./docker/chatterbox
    container_name: chatterbox-tts
    restart: unless-stopped
    ports:
      - "5500:5500"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    healthcheck:
      test: ["CMD-SHELL", "curl -f http://localhost:5500/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### 4. Current Issues Identified

#### Issue 1: Misleading Comments
**File:** `src/voice/tts.py`
**Problem:** Comments say "F5-TTS as primary" but code uses Chatterbox

**Current Code:**
```python
self.current_engine = TTSEngine.CHATTERBOX  # F5-TTS as primary
```

**Should Be:**
```python
self.current_engine = TTSEngine.CHATTERBOX  # Chatterbox as primary (Docker-based)
```

#### Issue 2: Incomplete Docker Compose
**Problem:** Chatterbox TTS container not defined in docker-compose.yml
**Impact:** Manual container management required

#### Issue 3: Engine Info Mismatch
**File:** `src/voice/tts.py` in `get_engine_info()`
**Problem:** Returns incorrect availability information

**Current:**
```python
return {
    "current_engine": self.current_engine.value,
    "f5_tts_available": True,  # F5-TTS is primary ← WRONG
    "coqui_tts_available": False,
    "index_tts_available": False,  # IndexTTS disabled ← WRONG
    "available_engines": ["f5", "coqui"],
}
```

**Should Be:**
```python
return {
    "current_engine": self.current_engine.value,
    "chatterbox_tts_available": True,  # Primary Docker-based
    "coqui_tts_available": True,      # Fallback available
    "f5_tts_available": False,        # Temporarily disabled
    "index_tts_available": True,      # Available via Docker
    "available_engines": ["chatterbox", "coqui", "index_tts"],
}
```

## Setup Instructions (CORRECTED)

### 1. Build and Run Chatterbox TTS Container

```bash
# Build Chatterbox TTS container
cd /mnt/d/ARCHER_SWARM
docker build -t chatterbox-tts -f docker/chatterbox/Dockerfile .

# Run Chatterbox TTS container
docker run -d --name chatterbox-tts \
  -p 5500:5500 \
  --gpus all \
  chatterbox-tts

# Test Chatterbox TTS
curl -X POST http://localhost:5500/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello from ARCHER"}' \
  --output test.wav
```

### 2. Update TTS Configuration

**Fix the misleading comments in `src/voice/tts.py`:**

```python
# Change line 82 comment from:
self.current_engine = TTSEngine.CHATTERBOX  # F5-TTS as primary

# To:
self.current_engine = TTSEngine.CHATTERBOX  # Chatterbox as primary (Docker-based)
```

### 3. Update Engine Info Method

**Fix `get_engine_info()` in `src/voice/tts.py`:**

```python
def get_engine_info(self) -> Dict[str, Any]:
    """Get engine information."""
    return {
        "current_engine": self.current_engine.value,
        "chatterbox_tts_available": True,  # Primary Docker-based
        "coqui_tts_available": True,      # Fallback available
        "f5_tts_available": False,        # Temporarily disabled due to conflicts
        "index_tts_available": True,      # Available via Docker
        "available_engines": ["chatterbox", "coqui", "index_tts"],
    }
```

### 4. Complete Docker Compose Setup

**Add Chatterbox service to `docker-compose.yml`:**

```yaml
services:
  chatterbox-tts:
    build: ./docker/chatterbox
    container_name: chatterbox-tts
    restart: unless-stopped
    ports:
      - "5500:5500"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    healthcheck:
      test: ["CMD-SHELL", "curl -f http://localhost:5500/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Then update the main ARCHER service to depend on it:

```yaml
archer:
  # ... existing config ...
  depends_on:
    chatterbox-tts:
      condition: service_healthy
```

## Testing the Corrected Architecture

### 1. Test Chatterbox TTS Directly

```bash
# Test Chatterbox TTS API
python3 -c "
import requests
import tempfile
import sounddevice as sd
import soundfile as sf

response = requests.post(
    'http://localhost:5500/tts',
    json={'text': 'Testing Chatterbox TTS integration'},
    timeout=120
)

if response.status_code == 200:
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        f.write(response.content)
        temp_path = f.name
    
    data, fs = sf.read(temp_path)
    print(f'✅ Chatterbox TTS working! Audio: {len(data)} samples at {fs}Hz')
    sd.play(data, fs)
    sd.wait()
else:
    print(f'❌ Chatterbox TTS failed: {response.status_code}')
"
```

### 2. Test TTS Manager Integration

```bash
# Test TTS manager with Chatterbox
python3 -c "
from src.voice.tts import get_tts_manager

manager = get_tts_manager()
info = manager.get_engine_info()
print(f'Current engine: {info[\"current_engine\"]}')
print(f'Available engines: {info[\"available_engines\"]}')

# Test speech generation
success = manager.speak('Hello, this is ARCHER with corrected TTS architecture')
print(f'TTS test result: {\"✅ Success\" if success else \"❌ Failed\"}')
"
```

### 3. Test Full System Integration

```bash
# Test complete system
docker-compose up -d

# Wait for services
echo "Waiting for services to start..."
sleep 15

# Test health endpoints
curl http://localhost:5001/health
echo ""
curl http://localhost:5500/health

# Test TTS through main system
python3 -c "
from src.voice.tts import get_tts_manager
manager = get_tts_manager()
success = manager.speak('ARCHER system integration test successful')
print(f'System integration: {\"✅ Working\" if success else \"❌ Failed\"}')
"
```

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. Chatterbox Container Fails to Start

**Symptoms:**
- Container exits immediately
- GPU not detected
- Port 5500 not responding

**Solutions:**
```bash
# Check container logs
docker logs chatterbox-tts

# Test GPU availability in container
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi

# Rebuild with verbose output
docker build --no-cache -t chatterbox-tts -f docker/chatterbox/Dockerfile .
```

#### 2. TTS Manager Still Uses Wrong Engine

**Symptoms:**
- Logs show wrong engine
- TTS fails silently

**Solutions:**
```bash
# Verify current engine setting
python3 -c "
from src.voice.tts import get_tts_manager
manager = get_tts_manager()
print(f'Current engine: {manager.current_engine.value}')
"

# Force engine switch if needed
python3 -c "
from src.voice.tts import get_tts_manager, TTSEngine
manager = get_tts_manager()
manager.switch_engine(TTSEngine.CHATTERBOX)
print('Switched to Chatterbox')
"
```

#### 3. Audio Playback Issues

**Symptoms:**
- TTS generates but no sound
- Audio device errors

**Solutions:**
```bash
# Test audio device
python3 -c "
import sounddevice as sd
import numpy as np
sd.play(np.random.randn(1000), 44100)
sd.wait()
print('Audio device working')
"

# Check pulseaudio/ALSA
aplay -l  # List audio devices
pactl list sinks  # Check PulseAudio
```

## Performance Optimization

### GPU Resource Management

```bash
# Monitor GPU usage
watch -n 1 nvidia-smi

# Limit GPU memory for Chatterbox
docker run --gpus all --memory="8g" chatterbox-tts
```

### Container Resource Limits

```yaml
# Add to docker-compose.yml
chatterbox-tts:
  # ... existing config ...
  deploy:
    resources:
      limits:
        cpus: '2.0'
        memory: '4G'
      reservations:
        memory: '2G'
```

## Future Architecture Improvements

### 1. Complete Docker Integration
- Add all TTS engines to docker-compose.yml
- Implement proper health checks
- Add service dependencies

### 2. Engine Selection Strategy
- Implement automatic fallback
- Add engine health monitoring
- Implement performance-based selection

### 3. Dependency Conflict Resolution
- Create comprehensive dependency matrix
- Implement version pinning strategy
- Add conflict detection scripts

### 4. Monitoring and Logging
- Centralized logging for all containers
- Performance metrics collection
- Health dashboard integration

## Conclusion

### Key Takeaways

1. **Chatterbox is the PRIMARY TTS engine** (Docker-based)
2. **Dependency conflicts necessitate Docker architecture**
3. **F5-TTS is temporarily disabled** due to conflicts
4. **Current implementation needs minor fixes** (comments, engine info)
5. **Docker Compose needs Chatterbox service** for complete integration

### Immediate Action Items

✅ **Fix misleading comments** in `src/voice/tts.py`
✅ **Update engine info method** to reflect correct availability
✅ **Add Chatterbox to docker-compose.yml**
✅ **Test Chatterbox TTS container**
✅ **Verify full system integration**

### Long-term Strategy

- **Complete containerization** of all components
- **Implement proper service discovery**
- **Add comprehensive monitoring**
- **Document dependency requirements** clearly
- **Implement automated testing** for all TTS engines

## Support

For additional support:
- Check container logs: `docker-compose logs -f`
- Test individual containers: `docker run -it --entrypoint /bin/bash chatterbox-tts`
- Review TTS debug log: `/mnt/d/ARCHER_SWARM/f5tts_debug.log`
- Check service health: `curl http://localhost:5500/health`

**Document Version:** 2.0
**Last Updated:** 03 January 2025
**Author:** ARCHER System Analysis (Corrected)