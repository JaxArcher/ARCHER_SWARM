# ARCHER System Audit & Architecture Assessment

## Executive Summary

ARCHER system audit reveals critical dependency conflicts, architectural misalignment, and infrastructure issues. The system is currently WSL-based but needs Windows-native conversion. LLM has been moved to network endpoint. Camera and microphone need separation for better reliability.

## Current Issues Identified

### 🔴 Critical Failures
1. **Missing Dependencies**: torch, torchaudio, sounddevice, webrtcvad, openwakeword, mediapipe
2. **Audio Device Access**: "Error querying device -1" crashes voice pipeline
3. **SpeechBrain Model Corruption**: [WinError 1920] file access errors
4. **LLM Routing Failure**: All models failing (quota exceeded, 404 errors, no local server)

### 🟡 High Priority Issues
5. **Deprecated HuggingFace API**: use_auth_token parameter removed
6. **Wake Word Model Paths**: openWakeWord cannot find models
7. **TTS Engine Failures**: Neither IndexTTS nor Coqui TTS working

### 🟢 Medium Priority Issues
8. **GUI Appearance**: Basic QLabel interface, not matching intended design
9. **Webcam Integration**: Local webcam dependencies causing issues
10. **Configuration Inconsistencies**: Mixed WSL/Windows paths

## Architectural Recommendations

### 1. Windows Native Conversion
**Problem**: WSL introduces audio/camera passthrough complexity
**Solution**: Full Windows native Python environment

**Benefits**:
- Direct hardware access (no WSL complications)
- Better Windows ecosystem integration
- Simplified debugging and deployment
- Access to Windows-specific libraries

### 2. Network-First Service Architecture
**Current**: Monolithic local hardware coupling
**Recommended**: Modular network service clients

```
ARCHER Core (Windows Native)
├── Voice Service → Network LLM (169.254.123.237:1234)
├── Vision Service → Network Camera (RTSP/HTTP)
├── Audio Input → Dedicated USB Microphone
└── GUI → Windows Native Display
```

### 3. Service Separation
**Voice**: Independent from camera (separate microphone)
**Vision**: Network camera streams only
**LLM**: HTTP client to network endpoint
**GUI**: Windows-native Qt interface

## Dependency Migration Plan

### Remove (Problematic/WSL-focused)
- sounddevice (WSL audio issues)
- mediapipe (heavy, camera-coupled)
- webrtcvad (Linux-focused)
- openwakeword (model compatibility)

### Add (Windows Native)
- pyaudio (Windows audio)
- opencv-python (camera/network streams)
- requests (network services)
- pyttsx3 (Windows TTS)
- speechrecognition (simpler STT)

## LLM Configuration Update

**Network Endpoint**: http://169.254.123.237:1234

**Required Changes**:
1. Update LLM router to use HTTP client instead of local connectors
2. Remove local LLM server dependencies
3. Implement simple REST API client for chat completions

## Implementation Roadmap

### Phase 1: Foundation (Windows Native)
1. Create new conda environment: `archer-windows`
2. Install Windows-compatible dependencies
3. Set up Windows audio (pyaudio)
4. Test basic Windows GUI

### Phase 2: Network Services
1. Implement LLM HTTP client for 169.254.123.237:1234
2. Design network camera client (RTSP/HTTP streams)
3. Separate voice input from vision pipeline
4. Update configuration for network endpoints

### Phase 3: Integration
1. Connect all services through event bus
2. Test end-to-end voice → LLM → response flow
3. Add network camera vision processing
4. Polish Windows GUI interface

### Phase 4: Optimization
1. Performance tuning for Windows
2. Error handling and recovery
3. Configuration management
4. Documentation updates

## Code Architecture Changes

### New Service Structure
```
src/
├── core/
│   ├── main.py              # Windows native entry point
│   └── event_bus.py         # Service communication
├── services/
│   ├── llm_client.py        # HTTP client to 169.254.123.237:1234
│   ├── camera_client.py     # Network camera streams
│   └── audio_client.py      # Windows pyaudio input
├── processing/
│   ├── voice/               # STT/TTS (mic only)
│   └── vision/              # Network camera processing
└── ui/
    └── windows_gui.py       # Windows native Qt interface
```

### LLM Client Implementation
```python
import requests

class NetworkLLMClient:
    def __init__(self, base_url="http://169.254.123.237:1234"):
        self.base_url = base_url + "/v1"  # Assuming OpenAI-compatible API
    
    def chat_completion(self, messages, model="local-model"):
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.7
        }
        response = requests.post(f"{self.base_url}/chat/completions", json=payload)
        return response.json()
```

### Windows Audio Implementation
```python
import pyaudio
import numpy as np

class WindowsAudioInput:
    def __init__(self, device_index=None, sample_rate=16000):
        self.audio = pyaudio.PyAudio()
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=sample_rate,
            input=True,
            input_device_index=device_index,
            frames_per_buffer=1024
        )
        self.sample_rate = sample_rate
    
    def read_audio(self, duration_ms=1000):
        frames = []
        num_frames = int(self.sample_rate * duration_ms / 1000)
        for _ in range(num_frames // 1024):
            data = self.stream.read(1024)
            frames.append(data)
        return b''.join(frames)
```

## Configuration Updates

### .env Changes
```
# LLM Configuration (Network)
LLM_BASE_URL=http://169.254.123.237:1234/v1
LLM_MODEL=local-llama-3-70b

# Audio Configuration (Windows Native)
AUDIO_BACKEND=pyaudio
AUDIO_DEVICE_INDEX=1  # Windows microphone device

# Vision Configuration (Network Camera)
CAMERA_URL=rtsp://192.168.1.100:554/stream
ENABLE_VISION=true

# Platform
PLATFORM=windows
```

## Testing Strategy

### Unit Tests
- LLM client connectivity to 169.254.123.237:1234
- Windows audio device enumeration
- Network camera stream access
- GUI component rendering

### Integration Tests
- Voice input → LLM → response flow
- Network camera → vision processing
- Event bus communication between services
- Error handling and recovery

### Performance Tests
- Audio latency (target: <100ms)
- LLM response time (target: <2s)
- Camera stream processing (target: 30fps)
- Memory usage stability

## Risk Mitigation

### Dependency Risks
- **Mitigation**: Use conda/pip freeze for reproducible environments
- **Fallback**: Include multiple audio libraries with automatic fallback

### Network Reliability
- **Mitigation**: Implement retry logic and connection pooling
- **Fallback**: Local TTS/cache for offline LLM scenarios

### Hardware Compatibility
- **Mitigation**: Device enumeration and automatic selection
- **Fallback**: Graceful degradation (text-only mode)

## Success Metrics

1. **Boot Time**: <10 seconds to full operation
2. **Audio Quality**: Clear voice capture without WSL artifacts
3. **LLM Reliability**: 99% success rate to network endpoint
4. **Camera Performance**: Smooth 1080p@30fps processing
5. **GUI Responsiveness**: <50ms UI updates
6. **Memory Usage**: <500MB steady state
7. **Error Rate**: <1% critical failures

## Next Steps After Restart

1. **Environment Setup**:
   ```bash
   conda create -n archer-windows python=3.11
   conda activate archer-windows
   pip install pyaudio opencv-python requests pyttsx3 speechrecognition
   ```

2. **LLM Client Implementation**:
   - Create `src/services/llm_client.py`
   - Test connection to http://169.254.123.237:1234

3. **Windows Audio Setup**:
   - Implement `src/services/audio_client.py`
   - Test microphone input with pyaudio

4. **Network Camera Design**:
   - Create `src/services/camera_client.py`
   - Test RTSP stream access

5. **GUI Enhancement**:
   - Improve Windows Qt interface
   - Add status indicators and controls

---

**Assessment Date**: December 13, 2025
**LLM Endpoint**: http://169.254.123.237:1234
**Target Platform**: Windows Native
**Architecture**: Network-First Services</content>
<parameter name="filePath">ARCHER_ARCHITECTURE_ASSESSMENT.md