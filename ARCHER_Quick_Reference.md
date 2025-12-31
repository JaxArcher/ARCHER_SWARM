# ARCHER Quick Reference Guide

## 📁 Project Structure

```
D:\ARCHER_SWARM/
├── backend/          # Backend services and core logic
├── src/             # Main source code (agents, memory, vision, voice)
├── modules/         # Module implementations
├── gui/            # GUI components (created during analysis)
├── scripts/         # Launch scripts (created during analysis)
├── docs/            # Documentation (created during analysis)
├── index-tts/        # TTS service
├── venv/            # Virtual environments
└── tests/           # Test files
```

## 🚀 Launch Commands

### GUI Launchers
```bash
# Main PyQt6 GUI
python archer_gui.py

# Desktop GUI variant
python archer_desktop_gui.py

# 3D Orb Interface
python archer_3d_orb_gui.py
```

### Backend Services
```bash
# Main backend
python src/main.py

# Service container
python backend/core/services/launch_services_container.py

# MCP service
python backend/core/services/launch_services_with_mcp.py
```

### Docker Services
```bash
# Start all services
docker-compose up

# Start specific service
docker-compose up ollama

# Build backend
docker-compose build archer-backend
```

## 🎤 Voice System

### Wake Word
- **Current:** "archer" (string matching)
- **Location:** Hardcoded in `stt_service.py`
- **Mechanism:** Case-insensitive substring search
- **Limitation:** No ML model, high false positives

### STT (Speech-to-Text)
- **Engine:** faster-whisper
- **GPU:** Required for best performance
- **Latency:** ~1-2 seconds
- **Quality:** High accuracy

### TTS (Text-to-Speech)
- **Options:** F5-TTS, IndexTTS, Bark
- **Current:** F5-TTS (containerized)
- **Quality:** Neural TTS, high quality
- **Streaming:** Supported

## 🖥️ GUI Components

### Main Widgets
- **Main Window:** `main_window.py`
- **Console:** `console_widget.py`
- **Orb:** `orb_widget.py`
- **Webcam:** `webcam_widget.py`
- **Canvas:** `canvas_widget.py`

### Audio Components
- **Mic Observer:** `mic_observer.py`
- **STT Service:** `stt_service.py`
- **TTS Service:** `tts_service.py`

## 🤖 Backend Services

### Core Components
- **State Manager:** `state_manager.py`
- **Memory:** `memory.py`, `memory_integration.py`
- **Database:** `database_manager.py`
- **Events:** `events.py`
- **Agents:** `backend/agents/`

### API Endpoints
```
GET  /health          # Health check
POST /api/v1/process  # Main processing
POST /api/v1/memory   # Memory operations
POST /api/v1/state    # State management
```

## 🧠 Memory System

### Components
- **ChromaDB:** Vector memory (`:8000`)
- **mem0:** Episodic memory
- **SQLite:** Structured storage
- **Integration:** `memory_integration.py`

### Usage
```python
from memory_integration import MemoryManager
mm = MemoryManager()
mm.save_observation("test observation")
results = mm.query_memories("test")
```

## 👁️ Computer Vision

### Components
- **Observer:** `vision/observer.py`
- **MediaPipe:** Face/hand/pose detection
- **OpenCV:** Camera processing
- **Features:** Real-time analysis

### Usage
```python
from vision.observer import Observer
obs = Observer()
obs.start_camera()
frame = obs.get_frame()
```

## 🐳 Containerization

### Current Services
```yaml
services:
  ollama:     # LLM inference (:11434)
  chroma:     # Vector DB (:8000)
  archer-backend: # Main backend (:8000)
```

### Missing Containers
- **STT Service** (faster-whisper isolation)
- **TTS Service** (F5-TTS isolation)
- **Vision Service** (MediaPipe isolation)
- **Memory Service** (ChromaDB + SQLite)

## 📦 Dependencies

### Key Files
- `requirements.txt` - Main dependencies
- `requirements-core.txt` - Backend services
- `requirements-gpu.txt` - GPU components
- `requirements-gui.txt` - GUI dependencies

### Conflicts
- **protobuf:** MediaPipe (3.x) vs mem0 (5.x)
- **Resolution:** Virtual environments

## ⚠️ Known Issues

### High Priority
1. **Wake Word:** String matching → False positives
2. **Dependencies:** protobuf version conflict
3. **Containerization:** Incomplete service isolation

### Medium Priority
1. **State Management:** Inconsistent patterns
2. **Memory:** Complex query optimization needed
3. **GUI Performance:** Resource-intensive widgets

### Low Priority
1. **Code Organization:** Mixed src/ vs backend/
2. **Documentation:** Missing API docs
3. **Testing:** Coverage unknown

## 🔧 Development Setup

### Python Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-gpu.txt
```

### GPU Requirements
- **CUDA:** 12.1+
- **cuDNN:** 8.9+
- **VRAM:** 8GB+ recommended
- **Drivers:** Latest NVIDIA

## 📊 Performance Notes

### Voice System
- **STT Latency:** ~1-2s (GPU)
- **TTS Latency:** ~500ms (GPU)
- **Wake Word:** Instant (string match)

### Vision System
- **FPS:** 15-30 (webcam)
- **Resolution:** 720p default
- **GPU Usage:** Medium

### Memory System
- **Query Time:** <100ms (vector)
- **Index Size:** Scales with data
- **Persistence:** Automatic

## 🔄 State Management

### Current States
```
IDLE → LISTENING → PROCESSING → RESPONDING → IDLE
```

### Event Flow
```
User Speech → Wake Word → STT → Processing → TTS → Response
```

## 📚 Key Files

### Configuration
- `.env` - Environment variables
- `backend/config/skills.yaml` - Agent skills
- `docker-compose.yml` - Container config

### Main Components
- `src/main.py` - Backend entry
- `archer_gui.py` - GUI entry
- `stt_service.py` - Voice input
- `memory_integration.py` - Memory system

## 🚨 Troubleshooting

### Common Issues

**Wake Word Not Working:**
- Check `stt_service.py` for hardcoded "archer"
- Verify microphone permissions
- Test with different audio sources

**Dependency Conflicts:**
- Use separate virtual environments
- Check protobuf versions
- Isolate GUI vs backend dependencies

**Container Failures:**
- Check GPU passthrough
- Verify volume mounts
- Review port conflicts

**Memory Errors:**
- Check ChromaDB connection
- Verify SQLite database
- Monitor memory usage

## 📈 Roadmap

### Immediate (1-2 weeks)
- [ ] Fix wake word system
- [ ] Resolve dependency conflicts
- [ ] Complete STT container
- [ ] Document API endpoints

### Short-term (2-4 weeks)
- [ ] TTS service container
- [ ] Vision service isolation
- [ ] State management refinement
- [ ] GUI performance optimization

### Long-term (1-3 months)
- [ ] Memory service microservice
- [ ] Complete containerization
- [ ] Production deployment
- [ ] Monitoring setup

## 📖 Quick Commands

```bash
# Start everything
docker-compose up -d
python archer_gui.py

# Test STT
python -c "from stt_service import STTService; stt = STTService(); print(stt.transcribe('test.wav'))"

# Test memory
python -c "from memory_integration import MemoryManager; mm = MemoryManager(); mm.save_observation('test')"

# Check logs
tail -f logs/*.log

# Test API
curl http://localhost:8000/health
```

## 🎯 Key Contacts & Resources

**Repository:** https://github.com/JaxArcher/ARCHER_SWARM.git

**Documentation:**
- `ARCHER_Project_Analysis_Report_20251230.md` (Full analysis)
- `docs/` (Project documentation)
- `README.md` (Setup instructions)

**Support:**
- Check `ARCHER_Issue_Log_21DEC2025.md` for known issues
- Review `tests/` for usage examples
- Examine `modules/` for implementation patterns

---