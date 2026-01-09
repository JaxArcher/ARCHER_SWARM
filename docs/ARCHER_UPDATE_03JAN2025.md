# ARCHER System Analysis and Setup Guide
**Date:** 03 January 2025
**Version:** 1.0

## Executive Summary

This document provides a comprehensive analysis of the ARCHER system architecture and detailed instructions for getting the GUI, TTS (Text-to-Speech), and backend components working. The ARCHER system is a sophisticated AI voice assistant with multiple components that need to be properly configured and integrated.

## System Architecture Overview

ARCHER consists of three main components:

1. **GUI (Graphical User Interface)**: Multiple GUI implementations including Gradio, Streamlit, and PyQt6
2. **Backend**: FastAPI-based backend with LLM integration
3. **TTS/STT**: Text-to-Speech and Speech-to-Text systems

## Component Analysis

### 1. GUI Components

#### Primary GUI Files:
- `archer_gui.py`: Main Gradio/Streamlit GUI with TTS testing
- `archer_desktop_gui.py`: PyQt6 desktop application with 4-quadrant layout
- `archer_3d_orb_gui.py`: 3D visualization GUI

#### Key Features:
- TTS testing interface with voice selection
- System status monitoring (GPU, memory, disk)
- Settings management
- Webcam integration (desktop GUI)
- Real-time conversation interface

#### Dependencies:
- Gradio (primary) or Streamlit (fallback)
- PyQt6 for desktop GUI
- OpenCV for webcam support
- Sounddevice/Pygame for audio playback

### 2. Backend Components

#### Primary Backend Files:
- `backend/main.py`: FastAPI backend with Ollama/LM Studio integration
- `backend/agents/`: Various AI agents (assistant, therapist, finance, etc.)
- `backend/conversation_manager.py`: Conversation flow management

#### Key Features:
- Dual LLM support: Ollama (GPU primary) + LM Studio (CPU fallback)
- Intent detection for PC control
- Reminder system
- Parallel verification system
- Memory integration (mem0)

#### Dependencies:
- FastAPI + Uvicorn
- Ollama or LM Studio for LLM functionality
- httpx for async HTTP requests
- Pydantic for data validation

### 3. TTS/STT Components

#### Primary TTS/STT Files:
- `src/voice/tts.py`: TTS manager with multiple engine support
- `src/voice/stt.py`: Speech-to-Text using Faster-Whisper
- `src/voice/wake_word.py`: Wake word detection
- `src/voice/voice_pipeline.py`: Complete voice processing pipeline

#### TTS Engines Supported:
1. **F5-TTS** (Primary, GPU-accelerated)
2. **Coqui TTS** (Fallback)
3. **Bark TTS** (Alternative)
4. **IndexTTS** (Container-based)
5. **Chatterbox** (Docker-based)

#### STT Engine:
- **Faster-Whisper**: GPU-accelerated speech recognition

#### Dependencies:
- Faster-Whisper for STT
- PyTorch with CUDA for GPU acceleration
- Sounddevice for audio capture
- Various TTS engine-specific dependencies

## Setup Instructions

### Prerequisites

#### System Requirements:
- **OS**: Linux (recommended), Windows (partial support), or WSL2
- **GPU**: NVIDIA GPU with CUDA 11.8+ support (recommended)
- **RAM**: 16GB+ recommended
- **Storage**: 50GB+ for models and dependencies

#### Required Software:
- Python 3.10+
- NVIDIA drivers (525+)
- CUDA 11.8
- cuDNN 8.6.0
- Docker (for container-based services)

### Installation Steps

#### 1. Clone the Repository

```bash
cd /mnt/d
git clone https://github.com/your-repo/ARCHER_SWARM.git
cd ARCHER_SWARM
```

#### 2. Set Up Python Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install base requirements
pip install -r requirements.txt
```

#### 3. Install Additional Dependencies

```bash
# Install TTS/STT specific dependencies
pip install faster-whisper sounddevice soundfile

# Install GUI dependencies
pip install gradio streamlit PyQt6 opencv-python

# Install backend dependencies
pip install fastapi uvicorn httpx
```

#### 4. Set Up LLM Backend

**Option A: Ollama (GPU - Recommended)**

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull required model
ollama pull llama3:8b

# Start Ollama service
ollama serve
```

**Option B: LM Studio (CPU - Fallback)**

```bash
# Download and install LM Studio from https://lmstudio.ai/
# Load a compatible model (e.g., llama-3.2-1b-instruct)
# Start LM Studio server on port 1234
```

#### 5. Set Up TTS Engines

**F5-TTS Setup:**

```bash
# Install F5-TTS dependencies
pip install f5-tts torch==2.0.1+cu118 --extra-index-url https://download.pytorch.org/whl/cu118

# Test F5-TTS
python3 -c "
from f5_tts.api import F5TTS
import torch
model = F5TTS(model='F5TTS_v1_Base', device='cuda' if torch.cuda.is_available() else 'cpu')
print('F5-TTS ready')
"
```

**Coqui TTS Setup:**

```bash
pip install TTS
```

#### 6. Configure Environment Variables

Create a `.env` file in the project root:

```env
# LLM Configuration
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3:8b
LMSTUDIO_URL=http://localhost:1234/v1
LMSTUDIO_MODEL=llama-3.2-1b-instruct

# TTS Configuration
FAST_WHISPER_MODEL=base.en
FAST_WHISPER_DEVICE=cuda
FAST_WHISPER_COMPUTE_TYPE=float16

# System Configuration
ARCHER_ENV=development
DEBUG=true
```

### Running the System

#### 1. Launch Backend

```bash
# Start the FastAPI backend
cd /mnt/d/ARCHER_SWARM
python3 backend/main.py
```

The backend will start on `http://localhost:8000`

#### 2. Launch GUI

**Option A: Gradio GUI**

```bash
python3 archer_gui.py
```

Access at `http://localhost:7860`

**Option B: Desktop GUI**

```bash
python3 archer_desktop_gui.py
```

#### 3. Test TTS Functionality

```bash
# Test TTS directly
python3 -c "
from src.voice.tts import get_tts_manager
manager = get_tts_manager()
success = manager.speak('Hello, this is ARCHER voice assistant')
print(f'TTS test result: {success}')
"
```

#### 4. Test STT Functionality

```bash
# Test STT
python3 -c "
from src.voice.stt import SpeechToText
import numpy as np

stt = SpeechToText()
# Generate some test audio (silence in this case)
test_audio = np.zeros(16000, dtype=np.float32)
result = stt.transcribe(test_audio)
print(f'STT test result: {result}')
"
```

### Complete System Launch

Use the provided launch script:

```bash
chmod +x launch_archer_complete.sh
./launch_archer_complete.sh
```

This script will:
1. Check system dependencies
2. Launch backend on available port
3. Launch desktop GUI
4. Test voice components
5. Test agent system

## Troubleshooting

### Common Issues and Solutions

#### 1. GUI Not Starting

**Symptoms:**
- Gradio/Streamlit import errors
- PyQt6 display issues

**Solutions:**
- Ensure all GUI dependencies are installed
- For headless environments, ensure Xvfb is running
- Check display environment variables

```bash
# Start Xvfb for headless
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99
```

#### 2. TTS Not Working

**Symptoms:**
- F5-TTS import errors
- Audio playback failures

**Solutions:**
- Verify CUDA and PyTorch installation
- Test with fallback TTS engines
- Check audio device permissions

```bash
# Test audio playback
python3 -c "
import sounddevice as sd
import numpy as np
sd.play(np.random.randn(1000), 44100)
sd.wait()
"
```

#### 3. Backend Connection Issues

**Symptoms:**
- Ollama/LM Studio connection failures
- API endpoint not responding

**Solutions:**
- Verify Ollama/LM Studio services are running
- Check port conflicts
- Test backend health endpoint

```bash
# Test backend health
curl http://localhost:8000/health
```

#### 4. STT Not Working

**Symptoms:**
- Faster-Whisper import errors
- Transcription failures

**Solutions:**
- Verify CUDA availability
- Test with CPU fallback
- Check microphone permissions

```bash
# Test STT with CPU
python3 -c "
from src.voice.stt import SpeechToText
stt = SpeechToText(device='cpu', compute_type='int8')
print('STT ready with CPU')
"
```

## System Integration

### Component Communication Flow

```
User → GUI → Backend → LLM → TTS → Audio Output
User → Microphone → STT → Backend → LLM → Response
```

### Key Integration Points

1. **GUI ↔ Backend**: HTTP API calls to FastAPI endpoints
2. **Backend ↔ LLM**: Ollama/LM Studio API calls
3. **Backend ↔ TTS**: Direct function calls to TTS manager
4. **GUI ↔ STT**: Direct integration for voice input

## Performance Optimization

### GPU Acceleration

- **CUDA**: Ensure all GPU-accelerated components use CUDA
- **TensorRT**: Consider TensorRT for Faster-Whisper optimization
- **Memory Management**: Monitor GPU memory usage

### System Monitoring

```bash
# Monitor GPU usage
watch -n 1 nvidia-smi

# Monitor system resources
top
htop
```

## Future Enhancements

### Planned Improvements

1. **TTS Engine Stability**: Improve F5-TTS reliability
2. **Multi-Agent System**: Enhance agent coordination
3. **Cross-Platform Support**: Better Windows compatibility
4. **Containerization**: Docker Compose for easy deployment
5. **Performance Monitoring**: Integrated system metrics

## Conclusion

This guide provides comprehensive instructions for setting up and running the ARCHER system. The system consists of multiple interconnected components that require proper configuration and dependency management. Follow the step-by-step instructions to get the GUI, TTS, and backend components working together.

## Support

For additional support or troubleshooting:
- Check the project documentation
- Review log files (`backend.log`, `gui.log`, `f5tts_debug.log`)
- Consult the error messages and stack traces
- Refer to the component-specific documentation

**Document Version:** 1.0
**Last Updated:** 03 January 2025
**Author:** ARCHER System Analysis