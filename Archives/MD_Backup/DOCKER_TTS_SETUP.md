# Docker Setup Guide for ARCHER TTS

## Overview
ARCHER uses containerized TTS engines to ensure proper environment isolation and SOTA performance. This guide explains how to set up and run the TTS containers.

## Prerequisites
- Docker and Docker Compose installed
- NVIDIA GPU (recommended for IndexTTS)
- At least 16GB RAM
- 50GB free disk space

## Quick Start

1. **Clone and navigate to ARCHER:**
   ```bash
   cd /path/to/ARCHER_SWARM
   ```

2. **Start all TTS services:**
   ```bash
   docker-compose up --build -d
   ```

3. **Check service status:**
   ```bash
   docker-compose ps
   ```

4. **Test TTS functionality:**
   ```bash
   curl -X POST http://localhost:5002/tts \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello from ARCHER TTS"}' \
     --output test.wav
   ```

## Service Architecture

### IndexTTS Container (indextts)
- **Port**: 7861
- **GPU**: Required for optimal performance
- **Models**: Pre-installed checkpoints
- **API**: Gradio web interface at `/`
- **Health**: GET `/health`

### Coqui TTS Container (coqui-tts)
- **Port**: 5002
- **GPU**: Optional
- **Models**: Download on first use
- **API**: POST `/tts` with JSON payload
- **Health**: GET `/health`

### Bark TTS Container (bark-tts)
- **Port**: 5003
- **GPU**: Recommended
- **Models**: Preload on startup
- **API**: POST `/tts` with JSON payload
- **Health**: GET `/health`

## Manual Container Management

### Build Individual Services
```bash
# Build IndexTTS
docker-compose build indextts

# Build Coqui TTS
docker-compose build coqui-tts

# Build Bark TTS
docker-compose build bark-tts
```

### Start Individual Services
```bash
# Start only IndexTTS
docker-compose up indextts

# Start TTS services only
docker-compose up indextts coqui-tts bark-tts
```

### View Logs
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs indextts

# Follow logs
docker-compose logs -f coqui-tts
```

## Troubleshooting

### GPU Issues
If GPU is not available, modify `docker-compose.yml`:
```yaml
deploy:
  resources:
    reservations:
      devices: []  # Remove GPU reservation
```

### Memory Issues
Increase memory limits in `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      memory: 8G
```

### Model Download Issues
Check network connectivity and increase timeout:
```bash
docker-compose exec coqui-tts bash
# Inside container, manually download models
```

## Development

### Local TTS Testing
```python
from src.voice.tts import get_tts_manager
tts = get_tts_manager()
result = tts.speak("Test message")
print(f"TTS Result: {result}")
```

### Container API Testing
```bash
# Test Coqui TTS
curl -X POST http://localhost:5002/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello World"}'

# Test Bark TTS
curl -X POST http://localhost:5003/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello World", "speaker": "v2/en_speaker_6"}'
```

## Performance Optimization

### GPU Memory
- IndexTTS: ~4GB VRAM
- Bark TTS: ~2GB VRAM
- Coqui TTS: ~1GB VRAM

### CPU Fallback
All containers support CPU-only operation by removing GPU reservations.

### Model Caching
Models are cached in Docker volumes for faster startup on subsequent runs.