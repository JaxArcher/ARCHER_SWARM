# T020: TTS Engine Implementation & Containerization

## Overview
Implement a containerized Text-to-Speech system supporting IndexTTS, Coqui TTS, and Bark TTS with proper Docker isolation and HTTP API communication.

## Objectives
- Create Docker containers for each SOTA TTS engine
- Implement HTTP API communication between containers
- Remove pyttsx3 dependency (not approved for ARCHER)
- Ensure proper environment isolation for TTS engines
- Integrate containerized TTS with desktop GUI

## Technical Specifications

### TTS Engine Priority (Approved Only)
1. **IndexTTS** - SOTA GPU-accelerated neural TTS (Container: indextts)
2. **Coqui TTS** - High-quality offline TTS (Container: coqui-tts)
3. **Bark TTS** - Expressive AI-generated voices (Container: bark-tts)
4. **Console Output** - Text output when no TTS available

### Container Architecture
- **indextts**: IndexTTS with uv environment, GPU support
- **coqui-tts**: Flask API server with Coqui TTS models
- **bark-tts**: Flask API server with Bark TTS models
- **archer-backend**: Main application with TTS manager

### TTS Manager Features
- **HTTP API Communication**: RESTful communication with TTS containers
- **Automatic Service Detection**: Health checks for container availability
- **Graceful Fallback**: Local installation fallback when containers unavailable
- **Cross-Platform Audio**: WSL, Linux, Windows audio playback
- **Voice Cloning**: Support for custom voice prompts

### Docker Implementation

#### IndexTTS Container
- Base: python:3.10-slim
- Package manager: uv
- GPU support: NVIDIA CUDA
- API: Gradio web interface
- Models: Pre-downloaded checkpoints

#### Coqui TTS Container
- Base: python:3.10-slim
- TTS library: Coqui TTS
- API: Flask REST API
- Models: Download on first use

#### Bark TTS Container
- Base: python:3.10-slim
- TTS library: Bark from GitHub
- API: Flask REST API
- Models: Preload on startup

### Communication Protocol
- **Health Checks**: GET /health for service availability
- **TTS Generation**: POST /api/tts with JSON payload
- **Voice Selection**: Support for voice parameter
- **Error Handling**: Proper HTTP status codes

### GUI Integration
- TTS testing panel in desktop application
- Real-time status updates showing container status
- Engine information display
- Orb animation during speech generation

## Implementation Status
✅ Removed pyttsx3 dependency (not approved)
✅ Created Docker Compose setup for TTS containers
✅ Implemented HTTP API communication
✅ Container health checking
✅ Fallback to local installations
✅ GUI TTS testing panel updated
✅ Dockerfiles created for all TTS engines

## Docker Setup
```bash
# Build and start all services
docker-compose up --build

# Check service status
docker-compose ps

# View logs
docker-compose logs tts-service
```

## Testing Requirements
- Docker containers build and start successfully
- HTTP APIs respond correctly
- TTS generates audio via container APIs
- Fallback to local installations works
- GUI shows correct TTS status
- Audio playback works in container environment

## Next Steps
- Test Docker container deployment
- Implement voice cloning features
- Add streaming TTS for real-time responses
- Optimize container resource usage
- Add emotion and style controls