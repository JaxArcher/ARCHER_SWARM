# ARCHER Quick Reference
Date: Tue Dec 30 2025
Repository: https://github.com/JaxArcher/ARCHER_SWARM.git

## System Overview
ARCHER is a sophisticated AI assistant with voice interaction, computer vision, and multi-agent architecture. **Status: 83% functional** (5/6 core components working).

## Quick Start
```bash
# Launch with GUI
python src/main.py

# Voice-only mode
python -c "from src.voice.voice_pipeline import VoicePipeline; VoicePipeline().start()"

# Containerized deployment
docker-compose up
```

## Core Components Status

| Component | Status | Location | Notes |
|-----------|--------|----------|-------|
| **Voice Pipeline** | ✅ Working | `src/voice/` | STT + TTS + Wake Word |
| **GUI (PyQt6)** | ✅ Working | `src/ui/` | 3D orb, live transcription |
| **Computer Vision** | ✅ Working | `src/vision/` | MediaPipe, emotion detection |
| **Memory System** | ✅ Working | `src/memory/` | ChromaDB + mem0 + SQLite |
| **Agent System** | ✅ Working | `src/agents/` | 6 specialized agents |
| **Backend API** | ⚠️ Partial | `backend/` | FastAPI, needs completion |

## Voice System
- **Wake Word**: "archer" (string matching, needs ML model)
- **STT**: Faster-Whisper (GPU-accelerated)
- **TTS**: IndexTTS primary (containerized), fallbacks available
- **Voice Auth**: Disabled (protobuf conflict workaround)

## Containerization
- **Active Services**: archer-core, indextts, lm-studio, redis
- **GPU Support**: CUDA 11.8 configured
- **Missing**: Voice processing, vision services isolation

## Key Dependencies
- **GPU**: PyTorch, CUDA, faster-whisper, IndexTTS
- **Voice**: sounddevice, numpy, openwakeword
- **Vision**: opencv, mediapipe, deepface
- **Memory**: chromadb, mem0, sqlite3
- **GUI**: PyQt6, pyvista

## Critical Issues
1. **Wake Word**: Models missing, string matching only
2. **Dependencies**: protobuf conflict (MediaPipe vs mem0)
3. **Backend**: FastAPI integration incomplete
4. **Containerization**: GPU services not isolated

## Development Priorities
1. Fix wake word model integration
2. Resolve protobuf dependency conflicts
3. Complete backend API
4. Containerize remaining services

## Configuration
- **Environment**: `.env` files
- **Wake Word**: `wake_word_config.yaml` (exists but not used)
- **Skills**: `backend/config/skills.yaml`
- **Privacy**: `config/privacy_config.json`

## Launch Scripts
- `launch_archer.sh` - Linux main launcher
- `launch_archer.bat` - Windows launcher
- `run_gui.py` - GUI-only launcher
- `src/main.py` - Direct Python execution

## Testing
- Limited automated tests
- Manual testing via log files
- Integration tests needed
- Performance monitoring available

## Security Notes
- Local-first processing
- PII redaction in logs
- Verifier loops for critical actions
- HALT failsafe implemented

---
*For detailed analysis, see: ARCHER_Project_Analysis_Report_20251230.md*