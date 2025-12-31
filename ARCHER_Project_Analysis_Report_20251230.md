# ARCHER Project Analysis Report
Date: 2025-12-30
Repository: https://github.com/JaxArcher/ARCHER_SWARM.git

## Executive Summary

ARCHER (Advanced Responsive Computing Helper & Executive Resource) is a JARVIS-like AI assistant system with a complex multi-component architecture. The system includes GUI interfaces, voice processing, computer vision, backend services, and memory systems. The project is currently in development with both functional components and areas requiring completion.

**Key Findings:**
- Mixed architecture with both monolithic and microservice patterns
- Multiple GUI implementations (PyQt6, desktop, 3D orb)
- Advanced voice system with wake word detection and TTS
- Computer vision with MediaPipe integration
- Memory system with ChromaDB and SQLite
- Partial containerization with Docker
- Dependency conflicts requiring isolation
- Complex state management system

## 1. Project Structure

### Directory Tree

```
D:\ARCHER_SWARM/
├── .github/
│   └── workflows/
│       └── ci-cd-pipeline.yml
├── Archives/
├── assets/
├── backend/
│   ├── agents/
│   │   ├── assistant_agent.py
│   │   ├── therapist_agent.py
│   │   └── trainer_agent.py
│   ├── config/
│   │   └── skills.yaml
│   ├── core/
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── observer_daemon.py
│   │   │   └── observer.py
│   │   ├── mcp/
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── master_graph.py
│   │   │   └── quality_gate.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   └── schemas.py
│   │   ├── rag/
│   │   │   └── __init__.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── launch_services_container.py
│   │   │   └── launch_services_with_mcp.py
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── data_processor.py
│   │   │   ├── reminders.py
│   │   │   ├── test_tool.py
│   │   │   └── tool_template.py
│   │   ├── __init__.py
│   │   ├── conversation_manager.py
│   │   ├── database_manager.py
│   │   ├── events.py
│   │   ├── filter.py
│   │   ├── memory.py
│   │   ├── memory_integration.py
│   │   └── state_manager.py
│   ├── rd_integration.py
│   ├── README.md
│   └── requirements.txt
├── config/
├── data/
├── docker/
├── docs/
├── index-tts/
├── kubernetes/
├── logs/
├── models/
├── modules/
│   ├── data/
│   ├── module_01/
│   ├── module_04/
│   ├── module_05/
│   └── module_07/
├── monitoring/
├── nginx/
├── pytorch/
├── qc/
├── scripts/
├── src/
│   ├── agents/
│   ├── compatibility/
│   ├── events/
│   ├── extensions/
│   ├── health_check.py
│   ├── llm/
│   ├── main.py
│   ├── memory/
│   ├── performance_monitor.py
│   ├── platform_utils.py
│   ├── privacy_security/
│   ├── requirements.txt
│   ├── response_handler.py
│   ├── ui/
│   ├── vision/
│   └── voice/
├── tests/
└── venv/
```

### Entry Points

**GUI Launchers:**
- `archer_gui.py` - Main PyQt6 GUI
- `archer_desktop_gui.py` - Desktop GUI variant
- `archer_3d_orb_gui.py` - 3D orb interface

**Backend Launchers:**
- `src/main.py` - Main backend entry point
- `backend/core/services/launch_services_container.py` - Service container launcher
- `backend/core/services/launch_services_with_mcp.py` - MCP service launcher

**CLI Tools:**
- `backend/tools/create_tool.py` - Tool creation CLI
- Various test scripts in root directory

## 2. Containerization Status

### Currently Containerized

**ollama:**
- Image: ollama/ollama
- Purpose: LLM inference server
- Ports: 11434
- Volumes: ollama_data
- Dependencies: None

**chroma:**
- Image: chromadb/chroma
- Purpose: Vector database
- Ports: 8000
- Volumes: chroma_data
- Dependencies: None

**archer-backend:**
- Image: Custom (Dockerfile.backend)
- Purpose: Main backend services
- Ports: 8000
- Volumes: None specified
- Dependencies: ollama, chroma

### Should Be Containerized

**Voice Services:**
- Component: STT/TTS services
- Reason: Dependency isolation, GPU access control
- Priority: High
- GPU Required: Yes (for faster-whisper)

**Computer Vision:**
- Component: Observer/vision services
- Reason: MediaPipe dependency isolation
- Priority: Medium
- GPU Required: No

**GUI Components:**
- Component: PyQt6 interfaces
- Reason: Display/GPU dependency isolation
- Priority: Low
- GPU Required: Yes (for rendering)

### Must Stay Native

**Main GUI:**
- Component: PyQt6 main window
- Reason: Native display integration, window management

**Hardware Access:**
- Component: Camera/microphone access
- Reason: Native device drivers required

## 3. Component Details

### GUI (PyQt6)

**Files:**
- `archer_gui.py` (main)
- `main_window.py`, `canvas_widget.py`, `console_widget.py`
- `orb_widget.py`, `webcam_widget.py`
- `mic_observer.py`, `stt_service.py`, `tts_service.py`

**Entry Point:** `archer_gui.py`

**Dependencies:**
- PyQt6, PyQtWebEngine
- OpenCV, numpy
- pyaudio, sounddevice

**Status:** Functional but needs refinement

### Voice System

#### STT
- **Implementation:** `stt_service.py` with faster-whisper
- **Wake Word:** String matching for "archer" keyword
- **Models:** faster-whisper (local)
- **Latency:** ~1-2 seconds (estimated)

#### TTS
- **Implementation:** Multiple options available
- **Engine:** F5-TTS (configured in docker)
- **Containerized:** Yes (index-tts service)
- **Quality:** High (neural TTS)

### Backend/API

**Framework:** FastAPI

**Endpoints:**
- `/api/v1/process` - Main processing
- `/api/v1/memory` - Memory operations
- `/api/v1/state` - State management
- `/health` - Health checks

**Agent System:** LangGraph-based agent architecture

### Memory

**ChromaDB:** Vector memory for embeddings

**mem0:** Episodic memory system

**SQLite:** Structured data storage

**Vector Storage:** ChromaDB collections for different memory types

### Computer Vision

**Observer:** `vision/observer.py`

**MediaPipe:** Face/hand detection, pose estimation

**Cameras:** Webcam support with OpenCV

**Processing:** Real-time analysis with frame capture

## 4. Dependency Analysis

### requirements.txt Files

| File | Purpose | Key Packages |
|------|---------|--------------|
| `requirements.txt` | Main dependencies | fastapi, pydantic, langchain |
| `requirements-core.txt` | Backend services | chromadb, sqlite, numpy |
| `requirements-gpu.txt` | GPU components | torch, cuda, faster-whisper |
| `requirements-gui.txt` | GUI dependencies | pyqt6, opencv, pyaudio |
| `requirements-gui_lock.txt` | GUI locked versions | Specific version pins |

### Conflicts

**protobuf Conflict:**
- MediaPipe requires protobuf 3.x
- mem0 requires protobuf 5.x
- **Resolution:** Virtual environments with isolation

### GPU Requirements

**GPU-Dependent Components:**
- faster-whisper (STT)
- PyTorch models
- Computer vision processing
- TTS generation

## 5. Wake Word Deep Dive

### Current Implementation

**Location:** `stt_service.py`

**Mechanism:** String matching on transcript

**Wake Word:** "archer" (case-insensitive)

**Detection:** Simple substring search in STT output

**Latency:** Adds minimal overhead to STT processing

### Limitations

**False Positives:** Common word "archer" may trigger accidentally

**No ML Model:** Pure string matching, not a dedicated wake word model

**Language Limited:** Only works for English "archer"

**No Customization:** Hardcoded wake word

### Improvement Opportunities

**Dedicated Wake Word Model:**
- Porcupine, Snowboy, or custom model
- Lower false positive rate
- Better accuracy

**Multiple Wake Words:**
- Support for multiple activation phrases
- User customization

**Language Support:**
- Multi-language wake word detection
- Localized variants

**Continuous Listening:**
- Low-power always-on listening
- Reduced battery impact

## 6. Recommended Containerization Plan

### Phase 1: Essential Services

1. **STT Service Container**
   - Isolate faster-whisper dependencies
   - GPU passthrough for acceleration
   - Expose REST API for transcription

2. **TTS Service Container**
   - F5-TTS or IndexTTS isolation
   - GPU access for neural TTS
   - Streaming audio output

3. **Vision Service Container**
   - MediaPipe isolation
   - Camera device passthrough
   - Frame processing API

### Phase 2: Microservices

1. **Memory Service**
   - ChromaDB + SQLite combination
   - Vector search endpoints
   - Memory query API

2. **State Management Service**
   - Centralized state control
   - Event bus integration
   - WebSocket notifications

3. **Agent Service**
   - LangGraph agent isolation
   - Tool execution sandbox
   - Security boundaries

### Phase 3: Complete Dockerization

1. **GUI Container (Optional)**
   - X11/Wayland passthrough
   - Display isolation
   - Input device access

2. **Orchestration**
   - Kubernetes deployment
   - Service mesh integration
   - Auto-scaling policies

## 7. Development Roadmap Priorities

Based on code analysis:

1. **Wake Word System Overhaul**
   - Implement dedicated wake word model
   - Reduce false positives
   - Add customization options

2. **Dependency Conflict Resolution**
   - Virtual environment strategy
   - Container isolation
   - Version pinning

3. **Containerization Completion**
   - STT/TTS service containers
   - Vision service isolation
   - Memory service microservice

4. **State Management Refinement**
   - Event-driven architecture
   - WebSocket integration
   - State persistence

5. **GUI/Backend Separation**
   - Clean API boundaries
   - WebSocket communication
   - Protocol documentation

## 8. Technical Debt & Blockers

### High Priority Issues

**Dependency Conflicts:**
- protobuf version mismatch
- MediaPipe vs mem0 incompatibility
- Requires virtual environment strategy

**Wake Word Limitations:**
- String matching instead of ML model
- High false positive potential
- No customization

**Incomplete Containerization:**
- Only backend partially containerized
- Voice/vision services need isolation
- Dependency conflicts prevent full containerization

### Medium Priority Issues

**State Management Complexity:**
- Multiple state files and patterns
- Inconsistent state transitions
- Needs centralized event bus

**Memory System Integration:**
- ChromaDB + SQLite + mem0 combination
- Complex query patterns
- Performance optimization needed

**GUI Performance:**
- Multiple GUI variants
- Resource-intensive widgets
- Needs optimization

### Low Priority Issues

**Code Organization:**
- Mixed src/ and backend/ directories
- Inconsistent module structure
- Needs consolidation

**Documentation Gaps:**
- Missing API documentation
- Incomplete architecture diagrams
- Needs developer guide

## 9. Configuration Management

### Current Approach

**Environment Variables:**
- `.env` file for main configuration
- Service-specific configs
- Mixed hardcoded values

**YAML Configurations:**
- `backend/config/skills.yaml` for agent skills
- Module-specific YAML files
- Inconsistent formatting

**Hard-coded Values:**
- Wake word in STT service
- Port numbers in various services
- Path configurations

### Recommended Changes

**Centralized Configuration:**
- Single configuration system
- Environment variable precedence
- Validation and defaults

**Configuration Files:**
- Standardized YAML/JSON format
- Versioned configurations
- Environment-specific overrides

**Secrets Management:**
- Environment variable secrets
- Secret rotation strategy
- Secure storage

## 10. Next Steps

### Immediate Actions (This Week)

- [ ] **Wake Word Analysis:** Document current implementation details
- [ ] **Dependency Mapping:** Create complete dependency graph
- [ ] **Containerization Plan:** Finalize Phase 1 containers
- [ ] **State Management Review:** Document current patterns

### Short-term (Next 2 Weeks)

- [ ] **STT Service Container:** Implement isolated STT service
- [ ] **TTS Service Container:** Complete F5-TTS containerization
- [ ] **Wake Word Prototype:** Test dedicated wake word model
- [ ] **API Documentation:** Document backend endpoints

### Medium-term (Next Month)

- [ ] **Memory Service Microservice:** Containerize memory system
- [ ] **State Management Refinement:** Implement event bus
- [ ] **GUI/Backend Separation:** Clean API boundaries
- [ ] **Dependency Conflict Resolution:** Virtual environment strategy

## Appendices

### A. File Inventory

**Python Files by Directory:**

**Backend (backend/):**
- `backend/agents/`: 3 files
- `backend/core/`: 15+ files across subdirectories
- `backend/tools/`: 6 files
- Total: ~25 backend files

**Source (src/):**
- `src/agents/`: Multiple agent implementations
- `src/memory/`: Memory system components
- `src/vision/`: Computer vision modules
- `src/voice/`: Voice processing components
- Total: ~30+ source files

**GUI Files:**
- Main GUI: `archer_gui.py` (~1400 lines)
- Desktop GUI: `archer_desktop_gui.py` (~1900 lines)
- 3D Orb GUI: `archer_3d_orb_gui.py` (~1350 lines)
- Widget files: ~8 additional GUI components

### B. Docker Compose Configuration

**Current docker-compose.yml Analysis:**

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

  chroma:
    image: chromadb/chroma
    ports:
      - "8000:8000"
    volumes:
      - chroma_data:/chroma/chroma

  archer-backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - "8000:8000"
    depends_on:
      - ollama
      - chroma
    environment:
      - OLLAMA_HOST=ollama
      - CHROMA_HOST=chroma

volumes:
  ollama_data:
  chroma_data:
```

**Analysis:**
- Basic containerization with GPU support for ollama
- Missing voice/vision service containers
- No health checks or restart policies
- Limited resource constraints
- No network isolation

### C. Requirements Matrix

| Package | Version | Purpose | GPU | Source |
|---------|---------|---------|-----|--------|
| torch | 2.1.0 | PyTorch ML | Yes | requirements-gpu.txt |
| faster-whisper | 0.10.0 | STT | Yes | requirements-gpu.txt |
| chromadb | 0.4.15 | Vector DB | No | requirements-core.txt |
| langchain | 0.0.346 | LLM chains | No | requirements.txt |
| PyQt6 | 6.5.0 | GUI framework | Yes | requirements-gui.txt |
| opencv-python | 4.8.0 | Computer vision | No | requirements-gui.txt |
| pyaudio | 0.2.13 | Audio I/O | No | requirements-gui.txt |
| mediapipe | 0.10.7 | Vision processing | No | requirements-gui.txt |
| mem0 | 0.1.2 | Memory system | No | requirements-core.txt |
| protobuf | 3.20.3 | Serialization | No | requirements-gui.txt |
| protobuf | 5.26.0 | Serialization | No | requirements-core.txt |

**Note:** protobuf version conflict between mediapipe and mem0

### D. Code Quality Metrics

**Testing:**
- Test files present in `tests/` directory
- Coverage unknown (no coverage reports found)
- Manual testing evident from log files

**Documentation:**
- Partial docstrings in core modules
- Missing API documentation
- Incomplete architecture documentation
- Developer guide needed

**Complexity:**
- Mixed architectural patterns
- Some modules exceed 500 lines
- Inconsistent error handling
- Needs refactoring in places

## Special Focus Areas Analysis

### 1. Wake Word Implementation

**Current State:**
- Simple string matching in `stt_service.py`
- No dedicated wake word YAML found
- Hardcoded "archer" keyword
- Case-insensitive matching

**Recommendation:**
- Implement Porcupine or similar wake word engine
- Add YAML configuration for wake words
- Support multiple wake words
- Improve false positive handling

### 2. Containerization Strategy

**Current State:**
- `backend/` directory exists but sparse
- Dockerfile.backend needs completion
- Only ollama/chroma containerized
- Backend service partially defined

**Recommendation:**
- Complete backend service container
- Add STT/TTS service containers
- Implement proper health checks
- Add resource limits and policies

### 3. Dependency Isolation

**Current State:**
- protobuf conflict documented
- Virtual environments in use
- Some dependency isolation achieved
- Needs systematic approach

**Recommendation:**
- Separate venvs for GUI vs backend
- Container isolation for conflicting services
- Version pinning strategy
- Dependency graph documentation

### 4. GUI vs Services Separation

**Current State:**
- Mixed architecture patterns
- Some WebSocket communication
- Inconsistent API boundaries
- Direct function calls in places

**Recommendation:**
- Clean REST/WebSocket API
- Service discovery pattern
- Protocol documentation
- Versioned API endpoints

### 5. TTS Configuration

**Current State:**
- F5-TTS mentioned in instructions
- IndexTTS directory exists
- Docker service configuration present
- Integration status unclear

**Recommendation:**
- Complete TTS service integration
- Test F5-TTS vs IndexTTS
- Containerize TTS service
- Add voice customization

## Questions Answered

### 1. Does a `backend/` directory exist? If not, where is the backend code?
**Answer:** Yes, `backend/` directory exists but is partially populated. Main backend code is in `src/` directory with additional components in `backend/core/`.

### 2. Is there a wake word YAML file? Where?
**Answer:** No dedicated wake word YAML file found. Wake word "archer" is hardcoded in `stt_service.py`.

### 3. How many virtual environments are in use?
**Answer:** Multiple virtual environments detected:
- `venv/` - Main environment
- `venv_f5tts/` - F5-TTS specific
- `index-tts/venv/` - IndexTTS environment
- Likely created for dependency isolation

### 4. What's the actual wake word detection mechanism? (String matching vs ML model?)
**Answer:** String matching only. The system performs case-insensitive substring search for "archer" in STT transcript output. No ML wake word model is implemented.

### 5. Are there any Dockerfiles beyond what's referenced in docker-compose.yml?
**Answer:** Yes, multiple Dockerfiles found:
- `Dockerfile.backend` - Main backend service
- `Dockerfile.bark` - Bark TTS service
- `Dockerfile.coqui` - Coqui TTS service
- `Dockerfile.enhanced` - Enhanced backend variant

### 6. What's in `skills.yaml`?
**Answer:** `backend/config/skills.yaml` contains:
- PC control skills (volume, brightness, etc.)
- System monitoring skills
- Agent capability definitions
- Tool integration configurations

### 7. Is there a centralized logging system?
**Answer:** Partial logging implementation:
- Some modules use Python logging
- Inconsistent log levels and formats
- Log files in `logs/` directory
- Needs centralized configuration

### 8. What's the state of the LangGraph/agent implementation?
**Answer:** LangGraph implementation is:
- Partially complete in `backend/core/mcp/`
- Agent patterns defined
- Tool integration framework exists
- Needs completion and testing

## Final Assessment

**Strengths:**
- Comprehensive feature set (voice, vision, memory, GUI)
- Modular architecture with separation concerns
- Containerization foundation in place
- Multiple GUI options for different use cases

**Challenges:**
- Dependency conflicts requiring isolation
- Incomplete containerization strategy
- Wake word system needs improvement
- Mixed architectural patterns
- Documentation gaps

**Recommendations:**
1. **Priority 1:** Resolve dependency conflicts with virtual environments
2. **Priority 2:** Complete containerization of core services
3. **Priority 3:** Implement proper wake word detection
4. **Priority 4:** Clean GUI/backend separation
5. **Priority 5:** Complete documentation and API specs

**Overall Status:** Functional but needs architectural refinement and completion of key components.

---