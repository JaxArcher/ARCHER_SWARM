# ARCHER Hybrid Deployment

This guide provides a hybrid deployment where the desktop GUI runs on the host (for TTS access) while backend services run in containers.

## Architecture

- **Host (Windows)**: Desktop GUI + TTS playback
- **Containers**: Backend API, Ollama LLM, ChromaDB, Chatterbox TTS server

## Quick Start

### PowerShell
```powershell
.\launch_hybrid.ps1
```

### Command Prompt
```batch
launch_hybrid.bat
```

## Services Started

1. **Ollama** (container) - LLM server on port 11434
2. **ChromaDB** (container) - Vector database on port 8001
3. **ARCHER Backend** (container) - FastAPI server on port 8000
4. **Chatterbox TTS** (container) - TTS server on port 5501
5. **Desktop GUI** (host) - PyQt6 interface with TTS integration

## Environment Variables

The following are automatically set for the host GUI:

```powershell
PYTHONPATH=D:\ARCHER_SWARM
OLLAMA_HOST=localhost:11434
CHROMA_HOST=localhost:8001
BACKEND_HOST=localhost:8000
CHATTERBOX_HOST=localhost:5501
ENABLE_GUI=true
ENABLE_TTS=true
ENABLE_VISION=false
```

## TTS Integration

- **TTS Server**: Chatterbox container generates speech audio
- **Audio Playback**: Host GUI plays audio through system speakers
- **Voice Selection**: Supports multiple voices via Chatterbox API

## Troubleshooting

### GUI Won't Start
```powershell
# Install dependencies on host
pip install PyQt6 numpy requests sounddevice soundfile

# Check environment variables
echo $env:PYTHONPATH
echo $env:BACKEND_HOST
```

### TTS Not Working
```powershell
# Check TTS container
docker ps | findstr chatterbox

# Test TTS API directly
curl -X POST http://localhost:5501/tts -H "Content-Type: application/json" -d "{\"text\":\"Hello world\"}"
```

### Backend Connection Issues
```powershell
# Check backend container
docker ps | findstr archer-backend

# Test backend API
curl http://localhost:8000/health
```

## Stopping Services

```powershell
# Stop all containers
docker-compose -f docker-compose.working.yml down

# Stop TTS container
docker stop chatterbox
```

## Benefits

- **Full Desktop Integration**: GUI runs natively with system audio
- **Containerized Backend**: Isolated, reliable services
- **GPU Acceleration**: Backend and TTS use GPU in containers
- **Easy Development**: GUI can be modified without rebuilding containers

This hybrid approach gives you the best of both worlds: native desktop experience with containerized reliability.