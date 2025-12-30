# ARCHER Comprehensive Troubleshooting Report - 22DEC2025

## Executive Summary

This report presents a comprehensive analysis of ARCHER's current state, focusing on the launch failure, dependency conflicts, and architectural improvements needed to meet the specified requirements:

1. **GUI Launch** - PyQt6-based interface
2. **State-of-the-Art TTS** - IndexTTS on RTX 5080 GPU (pyttsx3 not approved)
3. **STT Integration** - Faster-Whisper with frontend connectivity
4. **LLM Connectivity** - Qwen LLM via LM Studio

## Current Launch Failure Analysis

### Error Sequence
```
Starting ARCHER...
WARNING:tensorflow:From D:\ARCHER_SWARM\venv\Lib\site-packages\tf_keras\src\losses.py:2976: 
The name tf.losses.sparse_softmax_cross_entropy is deprecated. 
Please use tf.compat.v1.losses.sparse_softmax_cross_entropy instead.

pygame 2.6.1 (SDL 2.28.4, Python 3.12.11)
Hello from the pygame community. https://www.pygame.org/contribute.html
WARNING:src.performance_monitor:psutil not available, system monitoring disabled
WARNING:src.llm.router:External access DISABLED - local models only
WARNING:speechbrain.utils.torch_audio_backend:SpeechBrain could not find any working torchaudio backend. 
Audio files may fail to load. Follow this link for instructions and troubleshooting: 
https://speechbrain.readthedocs.io/en/latest/audioloading.html
DEBUG:speechbrain.utils.checkpoints:Registered checkpoint save hook for _speechbrain_save
DEBUG:speechbrain.utils.checkpoints:Registered checkpoint load hook for _speechbrain_load
DEBUG:speechbrain.utils.checkpoints:Registered checkpoint save hook for save
DEBUG:speechbrain.utils.checkpoints:Registered checkpoint load hook for load
DEBUG:speechbrain.utils.checkpoints:Registered checkpoint save hook for _speechbrain_save
DEBUG:speechbrain.utils.checkpoints:Registered checkpoint load hook for _speechbrain_load
ARCHER exited.
```

### Root Cause: Early Exit in Launch Script

**Primary Issue**: The `launch_archer.bat` script uses a problematic launch command:
```batch
python -c "import src.compatibility; import src.main"
```

This command only imports the modules but doesn't actually execute the main function, causing ARCHER to exit immediately after imports complete.

### Secondary Issues Identified

1. **TensorFlow Deprecation Warning** - Non-critical but indicates outdated dependencies
2. **psutil Missing** - System monitoring disabled
3. **SpeechBrain torchaudio Backend Warning** - Audio loading may fail
4. **External Access Disabled** - LLM router limited to local models only

## Dependency and Compatibility Audit

### Critical Version Mismatches

| Dependency | Required Version | Installed Version | Compatibility Status |
|------------|------------------|-------------------|---------------------|
| torch | 2.0.1 | 2.9.1+cpu | ❌ MAJOR MISMATCH |
| torchaudio | 2.0.2 | 2.9.1+cpu | ❌ MAJOR MISMATCH |
| numpy | 1.24.3 | 2.2.6 | ❌ MAJOR MISMATCH |
| scipy | 1.10.1 | 1.16.3 | ❌ MAJOR MISMATCH |
| PyQt6 | 6.4.0 | 6.10.0 | ✅ Compatible |
| faster-whisper | 0.10.0 | 1.2.1 | ✅ Compatible |
| sentence-transformers | 2.2.2 | 5.2.0 | ⚠️ Minor mismatch |
| chromadb | 0.4.15 | 1.3.7 | ⚠️ Minor mismatch |

### GPU Compatibility Issues

**Critical Finding**: The installed PyTorch version (`2.9.1+cpu`) is CPU-only, but the requirements specify GPU-accelerated versions. This prevents:
- IndexTTS from running on RTX 5080 GPU
- Faster-Whisper GPU acceleration
- Any CUDA-based processing

### Missing Dependencies

1. **psutil** - Required for system monitoring but not installed
2. **SpeechBrain torchaudio backend** - Audio loading may fail
3. **IndexTTS** - Not installed (required for SOTA TTS)

## Architectural Review

### Current Structure Analysis

#### GUI System (✅ Functional)
- **Framework**: PyQt6 6.10.0
- **Components**: Main window, 3D orb animation, live transcription
- **Status**: GUI code is well-structured and should work when properly launched

#### TTS System (❌ Non-functional)
- **Primary Engine**: IndexTTS (not installed)
- **Fallbacks**: Coqui, Bark, Kokoro (containerized, not available locally)
- **Current State**: No functional TTS engine available
- **pyttsx3**: Present but not approved for use

#### STT System (⚠️ Partially Functional)
- **Engine**: Faster-Whisper 1.2.1
- **Status**: Should work but lacks GPU acceleration due to CPU-only PyTorch
- **Integration**: Connected to voice pipeline but may have performance issues

#### LLM Integration (⚠️ Limited)
- **Router**: Configured for external APIs (Anthropic, Google)
- **Local Models**: Disabled due to missing configuration
- **LM Studio**: No direct integration found
- **Qwen LLM**: No specific connector implemented

## Specific Component Analysis

### 1. GUI Launch Failure
**Issue**: The launch script doesn't execute main() function
**Solution**: Change launch command to:
```batch
python -c "import src.compatibility; from src.main import main; main()"
```

### 2. TTS System Issues
**Critical Problems**:
- IndexTTS not installed
- No local TTS fallback available
- pyttsx3 present but not approved

**Recommended Solution**:
```bash
# Install IndexTTS from source
cd index-tts
git submodule update --init --recursive
pip install -e .

# Or use approved alternative
pip install coqui-tts
```

### 3. STT System Issues
**Problems**:
- CPU-only PyTorch limits performance
- No frontend connectivity implemented

**Solution**:
```bash
# Install GPU-enabled PyTorch
pip uninstall torch torchaudio
pip install torch==2.0.1+cu118 torchaudio==2.0.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118
```

### 4. LLM Integration Issues
**Problems**:
- No LM Studio connector
- No Qwen LLM specific integration
- External access disabled

**Recommended Architecture**:
```python
# New LM Studio Connector
class LMStudioConnector:
    def __init__(self, base_url="http://localhost:1234/v1"):
        self.base_url = base_url
        self.client = OpenAI(base_url=base_url, api_key="lm-studio")
    
    def generate(self, prompt, model="qwen"):
        return self.client.completions.create(
            model=model,
            prompt=prompt
        )
```

## Comprehensive Solution Plan

### Phase 1: Immediate Fixes (Get GUI Launched)

1. **Fix Launch Script**:
```batch
@echo off
cd /d "D:\ARCHER_SWARM"
call venv\Scripts\activate.bat
set TF_ENABLE_ONEDNN_OPTS=0
echo Starting ARCHER...
python -c "import src.compatibility; from src.main import main; main()"
echo ARCHER exited.
pause
```

2. **Install Missing psutil**:
```bash
pip install psutil==5.9.5
```

### Phase 2: GPU Acceleration Setup

1. **Install GPU-enabled PyTorch**:
```bash
pip uninstall torch torchaudio numpy
pip install torch==2.0.1+cu118 torchaudio==2.0.2+cu118 numpy==1.24.3
```

2. **Verify CUDA Installation**:
```bash
nvcc --version
nvidia-smi
```

### Phase 3: TTS System Implementation

**Option A: IndexTTS (Recommended for RTX 5080)**
```bash
# Clone and install IndexTTS
cd /mnt/d/ARCHER_SWARM
git clone https://github.com/IndexTTS/IndexTTS.git index-tts
cd index-tts
pip install -e .

# Configure TTS to use IndexTTS
# Edit src/voice/tts.py to set INDEX_TTS as primary engine
```

**Option B: Coqui TTS (Fallback)**
```bash
pip install TTS
# Configure to use Coqui as fallback
```

### Phase 4: STT Optimization

1. **Configure Faster-Whisper for GPU**:
```python
# In src/voice/stt.py
stt = SpeechToText(
    model_name="medium.en",
    device="cuda",
    compute_type="float16"
)
```

2. **Frontend Connectivity**:
```javascript
// Add WebSocket connection to frontend
const sttSocket = new WebSocket('ws://localhost:8000/stt');
sttSocket.onmessage = (event) => {
    const transcription = event.data;
    updateTranscriptionDisplay(transcription);
};
```

### Phase 5: LM Studio Integration

1. **Add LM Studio Connector**:
```python
# src/llm/connectors/lm_studio_connector.py
from openai import OpenAI

class LMStudioConnector:
    def __init__(self, base_url="http://localhost:1234/v1"):
        self.base_url = base_url
        self.client = OpenAI(base_url=base_url, api_key="lm-studio")
    
    def generate(self, prompt, model="qwen", max_tokens=1024):
        response = self.client.completions.create(
            model=model,
            prompt=prompt,
            max_tokens=max_tokens
        )
        return response.choices[0].text
```

2. **Update LLM Router**:
```python
# In src/llm/router.py
from .connectors.lm_studio_connector import LMStudioConnector

class LLMRouter:
    def __init__(self):
        # Add LM Studio connector
        self.lm_studio = LMStudioConnector()
        self.connectors['lm_studio'] = self.lm_studio
        
        # Set Qwen as default local model
        self.assistant_model = os.getenv("ASSISTANT_MODEL", "lm_studio:qwen")
```

## Docker Containerization Strategy

### Recommended Container Structure

```yaml
# docker-compose.yml
version: '3.8'

services:
  archer-core:
    build: .
    environment:
      - ENABLE_GUI=true
      - ENABLE_VISION=false
      - CUDA_VISIBLE_DEVICES=0
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    ports:
      - "8000:8000"
      - "5000:5000"
    depends_on:
      - indextts
      - lm-studio
    
  indextts:
    image: indextts/indextts:latest-gpu
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    ports:
      - "7861:7861"
    
  lm-studio:
    image: lmstudio/lmstudio:latest
    ports:
      - "1234:1234"
    volumes:
      - ./models:/models
    environment:
      - MODEL=qwen
```

### Dockerfile Recommendations

```dockerfile
# Base image with CUDA support
FROM nvidia/cuda:11.8.0-base-ubuntu22.04

# Install Python and dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    libsndfile1 \
    portaudio19-dev \
    libasound2-dev \
    && rm -rf /var/lib/apt/lists/*

# Set up Python environment
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install IndexTTS
RUN git clone https://github.com/IndexTTS/IndexTTS.git /app/index-tts
WORKDIR /app/index-tts
RUN pip install -e .
WORKDIR /app

# Copy application code
COPY . .

# Set environment variables
ENV TF_ENABLE_ONEDNN_OPTS=0
ENV ENABLE_GUI=true
ENV ENABLE_VISION=false

# Launch command
CMD ["python", "src/main.py"]
```

## Performance Optimization Recommendations

### 1. Memory Management
```python
# Add to src/main.py
import gc
import torch

def optimize_memory():
    """Optimize memory usage for long-running sessions"""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()

# Call periodically in main loop
```

### 2. Audio Processing Pipeline
```python
# Optimize voice pipeline
class VoicePipeline:
    def __init__(self):
        # Use smaller chunk sizes for real-time processing
        self.chunk_size = 1024  # Reduced from 2048
        self.sample_rate = 16000  # Standard for speech
        
        # Enable GPU for all audio processing
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
```

### 3. GUI Performance
```python
# Add to ARCHERGUI.__init__()
def __init__(self):
    super().__init__()
    
    # Enable OpenGL acceleration
    self.setAttribute(Qt.WidgetAttribute.WA_NativeWindow)
    
    # Limit FPS for 3D orb
    self.orb_update_timer = QTimer()
    self.orb_update_timer.setInterval(30)  # ~30 FPS
    self.orb_update_timer.timeout.connect(self._update_orb)
```

## Security Considerations

### 1. Input Validation
```python
# Add to src/ui/archer_gui.py
def _on_input_submitted(self):
    user_input = self.input_field.text().strip()
    
    # Input validation
    if len(user_input) > 1000:  # Prevent excessively long inputs
        self.update_status("Input too long (max 1000 characters)")
        return
    
    if not user_input.isascii():  # Basic sanity check
        user_input = user_input.encode('ascii', 'ignore').decode('ascii')
```

### 2. LLM Response Filtering
```python
# Add to LLM Router
class LLMRouter:
    def _filter_response(self, response):
        """Filter potentially harmful LLM responses"""
        harmful_patterns = [
            r'\b(exec|execute|run|bash|sh)\b',
            r'\b(rm|remove|delete)\b.*\b(-rf|/)\b',
            r'\b(wget|curl)\b.*\b(http|https)\b'
        ]
        
        for pattern in harmful_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                return "I cannot assist with that request."
        
        return response
```

## Monitoring and Logging Enhancements

### 1. Comprehensive Logging
```python
# Add to src/main.py setup_logging()
def setup_logging():
    """Enhanced logging setup"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Separate log files for different components
    handlers = [
        logging.FileHandler(log_dir / "archer.log"),
        logging.FileHandler(log_dir / "gui.log"),
        logging.FileHandler(log_dir / "voice.log"),
        logging.FileHandler(log_dir / "llm.log"),
        logging.StreamHandler()
    ]
    
    # Add performance metrics logging
    performance_handler = logging.FileHandler(log_dir / "performance.log")
    handlers.append(performance_handler)
```

### 2. Health Check Endpoint
```python
# Add to src/main.py
from flask import Flask, jsonify

health_app = Flask(__name__)

@health_app.route('/health')
def health_check():
    """System health endpoint"""
    health_status = {
        "status": "healthy",
        "components": {
            "gui": "operational",
            "tts": "operational" if tts_available else "degraded",
            "stt": "operational" if stt_available else "degraded",
            "llm": "operational" if llm_available else "degraded",
            "memory": memory_usage(),
            "gpu": gpu_status()
        },
        "timestamp": datetime.now().isoformat()
    }
    return jsonify(health_status)

# Start in background thread
threading.Thread(target=lambda: health_app.run(port=5001), daemon=True).start()
```

## Implementation Roadmap

### Week 1: Core Functionality
- [ ] Fix launch script and get GUI running
- [ ] Install GPU-enabled PyTorch
- [ ] Set up IndexTTS on RTX 5080
- [ ] Basic STT functionality verification

### Week 2: LLM Integration
- [ ] Implement LM Studio connector
- [ ] Configure Qwen LLM integration
- [ ] Test LLM routing and response handling
- [ ] Add response filtering

### Week 3: Performance Optimization
- [ ] Implement memory management
- [ ] Optimize audio pipeline
- [ ] Enhance GUI performance
- [ ] Add monitoring endpoints

### Week 4: Testing and Deployment
- [ ] Comprehensive integration testing
- [ ] Docker containerization
- [ ] Performance benchmarking
- [ ] User acceptance testing

## Risk Assessment

### High Risk Items
1. **GPU Driver Compatibility** - RTX 5080 may require specific CUDA versions
2. **IndexTTS Installation** - Complex build process with potential failures
3. **LM Studio Integration** - API compatibility with Qwen models

### Mitigation Strategies
1. **GPU Drivers**: Use CUDA 11.8 with driver version 525+ for RTX 5080
2. **IndexTTS**: Prepare Coqui TTS fallback if installation fails
3. **LM Studio**: Implement comprehensive error handling and fallback to local models

## Conclusion

The current ARCHER launch failure is primarily caused by an incorrect launch script that doesn't execute the main function. However, the comprehensive audit reveals deeper architectural and dependency issues that prevent the system from meeting the specified requirements:

1. **GUI Launch**: Fixable with simple script modification
2. **TTS on RTX 5080**: Requires IndexTTS installation and GPU setup
3. **STT Integration**: Needs GPU acceleration and frontend connectivity
4. **LM Studio Integration**: Requires new connector implementation

The recommended approach is a phased implementation starting with immediate fixes, followed by GPU acceleration setup, TTS implementation, and finally LLM integration. The Docker containerization strategy provides a robust deployment solution that isolates dependency conflicts.

**Estimated Time to Full Implementation**: 4 weeks
**Critical Path**: IndexTTS installation and GPU configuration
**Success Metrics**: GUI launch, TTS audio output, STT transcription accuracy >90%, LLM response time <2s

## Appendix: Current Error Analysis

### Why "ARCHER exited" Appears
The launch script uses:
```batch
python -c "import src.compatibility; import src.main"
```

This only imports modules but doesn't call `main()`. The imports complete successfully, then Python exits normally, printing "ARCHER exited" from the batch script.

### Why No GUI Appears
The `main()` function contains the GUI initialization code:
```python
if gui_enabled:
    app = QApplication(sys.argv)
    main_window = ARCHERGUI()
    main_window.show()
    sys.exit(app.exec())  # This blocks and runs the GUI
```

Since `main()` is never called, the GUI code never executes.

### Why Warnings Appear
1. **TensorFlow**: From imported libraries, not critical
2. **psutil**: Missing dependency, non-critical
3. **SpeechBrain**: torchaudio backend issue, may cause audio failures
4. **External Access**: Configuration setting, not an error

All warnings are non-fatal but indicate suboptimal configuration.