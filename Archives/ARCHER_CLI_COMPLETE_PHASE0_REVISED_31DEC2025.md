# ARCHER — COMPLETE CLI Agent Instructions (REVISED)
**With GUI Integration & Proper Agent Naming**

---

## 🎯 CRITICAL UPDATE - GUI COMPONENTS EXIST!

**Discovery**: The following GUI components ALREADY EXIST and are functional:
- ✅ `gui_main.py` - Main GUI wrapper with state management
- ✅ `main_window.py` - 4-quadrant layout (webcam, console, orb, canvas)
- ✅ `webcam_widget.py` - Network camera feed widget
- ✅ `orb_widget.py` - 3D orb visualization  
- ✅ `console_widget.py` - Chat console with theme menu
- ✅ `canvas_widget.py` - Visualization canvas
- ✅ `stt_service.py` - STT with wake word detection
- ✅ `tts_service.py` - TTS service
- ✅ `state_manager.py` - System state management
- ✅ `memory_integration.py` - Mem0 memory integration

**Implication**: We don't need to BUILD a GUI - we need to INTEGRATE and ENHANCE it!

---

## 🏗️ REVISED DEVELOPMENT APPROACH

### Original Missing: GUI from scratch
### Actual Task: Connect existing GUI to new backend components

The GUI already has:
- 4-quadrant layout
- Webcam feed
- 3D orb animations
- Console with chat
- TTS/STT services (with wake word!)
- State management
- Memory integration

**What needs work**:
1. Connect GUI to Ollama/LM Studio backend
2. Wire STT button (push-to-talk) until wake word stable
3. Integrate Tier 0/Tier 1 vision with webcam widget
4. Connect agent events to orb animations
5. Test end-to-end flow

---

## 📋 AGENT NAMING CONVENTION

### DEV01 - Infrastructure & Setup
**Role**: Repository audit, environment setup, dependency management

### DEV02 - Backend Core (LLM Router)
**Role**: LLMRouter, connectors (Ollama, LM Studio), model routing

### DEV03 - Vision System
**Role**: Camera capture, Tier 0 detectors, Tier 1 analysis, policy engine

### DEV04 - Voice System
**Role**: STT/TTS integration, wake word, audio pipeline

### DEV05 - Agent Development
**Role**: Agent personalities, proactive scheduler, coordination

### DEV06 - Memory Systems
**Role**: Memory consolidation, episodic storage, profile management

### DEV07 - GUI Integration
**Role**: Connect GUI to backend, wire components, test flows

### DEV08 - Tools & Automation
**Role**: PC control, reminders, screen capture, specialized tools

### DEV09 - Quality & Testing
**Role**: Testing, validation, integration tests, bug fixes

### DEV10 - Documentation
**Role**: Documentation, deployment guides, user manuals

---

## ═══════════════════════════════════════════════════════════════
## PHASE 0 — Complete System Audit (DEV01, 6-8 hours)
## ═══════════════════════════════════════════════════════════════

### Goal
Document EVERYTHING that exists, what works, what's broken, and what's missing.

### Assigned Agent
**DEV01** (Infrastructure specialist)

### Subsection 0.1: Repository Structure Audit

**Commands**:
```powershell
# List all Python files
Get-ChildItem -Recurse -Filter "*.py" | Select-Object FullName | Out-File docs\audit\all_python_files.txt

# Check directory structure
tree /F /A > docs\audit\directory_tree.txt

# Check for virtual environments
Get-ChildItem -Recurse -Filter "*.venv*" -Directory | Select-Object FullName

# Check requirements files
Get-ChildItem -Filter "requirements*.txt" | ForEach-Object { 
    Write-Host "`n=== $($_.Name) ===`n"
    Get-Content $_
}
```

**Output File**: `docs/audit/0_repository_structure.md`

```markdown
# Repository Structure Audit

## Root Directory Contents
[LIST ALL FILES AND PURPOSE]

## Virtual Environments Found
- .venv: [STATUS]
- .venv_gui: [STATUS]  
- index-tts/.venv: [STATUS]

## Requirements Files
- requirements.txt: [PACKAGES]
- requirements-core.txt: [PACKAGES]
- requirements-gui.txt: [PACKAGES]
- requirements-gpu.txt: [PACKAGES]

## Docker Configuration
- docker-compose.yml: [SERVICES DEFINED]
- Running containers: [LIST]

## Critical Findings
- [FINDING 1]
- [FINDING 2]
```

---

### Subsection 0.2: GUI Components Audit

**Commands**:
```powershell
# Check GUI files
Get-Content gui_main.py | Select-Object -First 150
Get-Content main_window.py | Select-Object -First 150

# Check widgets
Get-Content webcam_widget.py | Select-Object -First 100
Get-Content orb_widget.py | Select-Object -First 100
Get-Content console_widget.py | Select-Object -First 100
Get-Content canvas_widget.py | Select-Object -First 100

# Check voice services
Get-Content stt_service.py | Select-Object -First 100
Get-Content tts_service.py | Select-Object -First 100

# Check state management
Get-Content state_manager.py | Select-Object -First 100
Get-Content memory_integration.py | Select-Object -First 100
```

**Output File**: `docs/audit/1_gui_components.md`

```markdown
# GUI Components Audit

## Main GUI Files

### gui_main.py
- **Status**: ✅ EXISTS
- **Purpose**: Main GUI wrapper with state management
- **Features**:
  - Session management (UUID-based)
  - State manager integration
  - Memory manager integration
  - Activity monitoring
  - Dormancy detection
  - Exception handling
- **Dependencies**: PyQt6, state_manager, memory_integration
- **Lines of code**: ~328
- **Last modified**: [DATE]
- **Issues found**: [LIST]

### main_window.py  
- **Status**: ✅ EXISTS
- **Purpose**: 4-quadrant main window layout
- **Layout**:
  ```
  ┌─────────────────┬─────────────────┐
  │   Webcam        │   Console       │
  │   (Top-Left)    │   (Top-Right)   │
  ├─────────────────┼─────────────────┤
  │   Orb           │   Canvas        │
  │   (Bottom-Left) │   (Bottom-Right)│
  └─────────────────┴─────────────────┘
  ```
- **Features**:
  - HTTP workers (non-blocking API calls)
  - Reminder checking
  - Backend integration
  - Theme support
  - Mic/camera controls
- **Backend URL**: http://localhost:8000/agent/invoke
- **Lines of code**: ~628
- **Issues found**: [LIST]

## Widget Components

### webcam_widget.py
- **Status**: ✅ EXISTS
- **Purpose**: Display network camera feed
- **Features**: [LIST FROM FILE]
- **Camera source**: [CHECK]
- **Frame rate**: [CHECK]
- **Issues**: [LIST]

### orb_widget.py
- **Status**: ✅ EXISTS  
- **Purpose**: 3D animated orb visualization
- **Features**: [LIST]
- **Animation states**: [LIST]
- **OpenGL**: [YES/NO]
- **Issues**: [LIST]

### console_widget.py
- **Status**: ✅ EXISTS
- **Purpose**: Chat console with history
- **Features**: [LIST]
- **Theme support**: [YES/NO]
- **Message formatting**: [CHECK]
- **Issues**: [LIST]

### canvas_widget.py
- **Status**: ✅ EXISTS
- **Purpose**: Visualization canvas
- **Features**: [LIST]
- **Drawing capabilities**: [CHECK]
- **Issues**: [LIST]

## Voice Services

### stt_service.py
- **Status**: ✅ EXISTS
- **Purpose**: Speech-to-text with wake word
- **Model**: faster-whisper
- **Wake word**: "archer" 
- **VAD**: webrtcvad
- **Device**: [CPU/GPU - CHECK]
- **Features**:
  - Wake word detection
  - Continuous listening
  - Voice activity detection
- **Issues**: [LIST]

### tts_service.py
- **Status**: ✅ EXISTS
- **Purpose**: Text-to-speech output
- **Engine**: [CHECK - pyttsx3/other]
- **Voice**: [CHECK]
- **Rate**: [CHECK]
- **Issues**: [LIST]

## State & Memory Management

### state_manager.py
- **Status**: ✅ EXISTS
- **Purpose**: System state coordination
- **Features**:
  - GUI state tracking
  - Audio route management
  - Dormancy detection
  - State transitions
- **Thread-safe**: [CHECK]
- **Issues**: [LIST]

### memory_integration.py
- **Status**: ✅ EXISTS
- **Purpose**: Mem0 memory system integration
- **Features**: [LIST FROM FILE]
- **Storage**: [CHECK]
- **Issues**: [LIST]

## Integration Status

### Current Connections
- GUI → Backend API: [WORKING/BROKEN]
- STT → Backend: [WORKING/BROKEN]
- TTS → Backend: [WORKING/BROKEN]
- Webcam → Vision: [WORKING/BROKEN]
- Orb → State: [WORKING/BROKEN]

### Missing Connections
- [CONNECTION 1]
- [CONNECTION 2]

## Critical Gaps

### Blocking Issues
1. [ISSUE]
2. [ISSUE]

### High Priority
1. [ISSUE]
2. [ISSUE]

### Nice to Have
1. [ISSUE]
2. [ISSUE]

## Recommendations

### Immediate Actions
1. [ACTION]
2. [ACTION]

### Phase Integration Tasks
1. [TASK]
2. [TASK]
```

---

### Subsection 0.3: Backend Components Audit

**Commands**:
```powershell
# Check main backend files
Get-Content main.py | Select-Object -First 150
Get-Content graph.py | Select-Object -First 150
Get-Content master_graph.py | Select-Object -First 150

# Check LLM routing
Test-Path src\llm\router.py
if (Test-Path src\llm\router.py) {
    Get-Content src\llm\router.py | Select-Object -First 150
}

# Check connectors
Get-ChildItem src\llm\connectors -ErrorAction SilentlyContinue | Select-Object Name

# Check agents
Get-ChildItem src\agents -ErrorAction SilentlyContinue -Recurse | Select-Object FullName
Get-ChildItem backend\agents -ErrorAction SilentlyContinue | Select-Object FullName

# Check vision
Get-ChildItem src\vision -ErrorAction SilentlyContinue | Select-Object Name

# Check memory
Get-Content memory.py | Select-Object -First 100
Get-Content memory_ops.py | Select-Object -First 100
```

**Output File**: `docs/audit/2_backend_components.md`

```markdown
# Backend Components Audit

## Entry Points

### main.py
- **Status**: [EXISTS/MISSING]
- **Purpose**: [DESCRIBE]
- **Imports**: [KEY IMPORTS]
- **Initialization**: [WHAT IT STARTS]
- **Issues**: [LIST]

### graph.py / master_graph.py
- **Status**: [EXISTS/MISSING]
- **Purpose**: [LangGraph MCP/other]
- **Agents**: [LIST]
- **Nodes**: [LIST]
- **Issues**: [LIST]

## LLM Router

### src/llm/router.py
- **Status**: [EXISTS/MISSING]
- **Current roles**: [LIST]
- **Missing roles**: observer
- **Models configured**: [LIST]
- **Connectors**: [LIST]
- **Issues**: [LIST]

## Connectors

### Existing Connectors
- [CONNECTOR]: [STATUS]

### Missing Connectors
- Ollama connector: [NEEDED]
- [OTHER]

## Agents

### src/agents/
- [FILE]: [PURPOSE] [STATUS]

### backend/agents/
- [FILE]: [PURPOSE] [STATUS]

### Personality Engine
- **Status**: [EXISTS/PARTIAL/MISSING]
- **Profiles**: [LIST]
- **Integration**: [STATUS]

## Vision System

### src/vision/
- **Files**: [LIST]
- **Current implementation**: [DESCRIBE]
- **Tier 0**: [EXISTS/MISSING]
- **Tier 1**: [EXISTS/MISSING]
- **Policy engine**: [EXISTS/MISSING]

## Memory Systems

### memory.py / memory_ops.py
- **Purpose**: [DESCRIBE]
- **Storage**: [ChromaDB/SQLite/other]
- **Features**: [LIST]
- **Integration status**: [DESCRIBE]

## Critical Findings

### What Works
- [ITEM]

### What's Broken
- [ITEM]

### What's Missing
- [ITEM]
```

---

### Subsection 0.4: Docker Services Audit

**Commands**:
```powershell
# Check docker-compose configuration
Get-Content docker-compose.yml

# List running containers
docker ps

# Check which services are defined but not running
docker-compose ps

# Check Ollama
curl http://localhost:11434/api/tags 2>&1

# Check ChromaDB  
curl http://localhost:8001/api/v1/heartbeat 2>&1

# Check Redis
docker exec archer-redis redis-cli ping 2>&1

# Check backend API
curl http://localhost:8000/health 2>&1
```

**Output File**: `docs/audit/3_docker_services.md`

```markdown
# Docker Services Audit

## Configured Services (from docker-compose.yml)

### Service: [NAME]
- **Image/Build**: [IMAGE]
- **Ports**: [PORTS]
- **Status**: [RUNNING/STOPPED/NOT DEFINED]
- **Health**: [HEALTHY/UNHEALTHY/NO CHECK]
- **Purpose**: [DESCRIBE]

[REPEAT FOR ALL SERVICES]

## Expected vs Actual

### Expected Services
- Ollama (port 11434) - GPU models
- ChromaDB (port 8001) - Vector storage
- Chatterbox TTS (port 5002) - Voice output
- F5-TTS (port 7860) - Alternative TTS
- Redis (port 6379) - Caching
- Backend API (port 8000) - Main API

### Actually Running
- [SERVICE]: [STATUS]

### Missing
- [SERVICE]: [WHY]

## Service Health Checks

### Ollama
- URL: http://localhost:11434
- Status: [REACHABLE/UNREACHABLE]
- Models: [LIST IF REACHABLE]

### ChromaDB
- URL: http://localhost:8001
- Status: [REACHABLE/UNREACHABLE]
- Collections: [LIST IF REACHABLE]

### Backend API
- URL: http://localhost:8000
- Status: [REACHABLE/UNREACHABLE]
- Endpoints: [LIST IF REACHABLE]

## Critical Issues

### Blocking
- [ISSUE]

### High Priority
- [ISSUE]

### Recommendations
- [ACTION]
```

---

### Subsection 0.5: Integration Points Audit

**Commands**:
```powershell
# Check event bus
Get-Content events.py | Select-Object -First 100

# Check how GUI connects to backend
Select-String -Path main_window.py -Pattern "http://localhost" -Context 2

# Check how agents subscribe to events
Select-String -Path main.py,src\main.py -Pattern "subscribe" -Context 2 -ErrorAction SilentlyContinue

# Check state management usage
Select-String -Path *.py -Pattern "get_state_manager" -List

# Check memory usage
Select-String -Path *.py -Pattern "ArcherMemoryManager|SemanticMemory" -List
```

**Output File**: `docs/audit/4_integration_points.md`

```markdown
# Integration Points Audit

## Event Bus

### events.py
- **Status**: [EXISTS/MISSING]
- **Implementation**: [DESCRIBE]
- **Events**: [LIST]
- **Publishers**: [LIST]
- **Subscribers**: [LIST]

## GUI ↔ Backend Communication

### Current Method
- **Protocol**: HTTP REST
- **Backend URL**: [URL FROM main_window.py]
- **Endpoints used**:
  - POST /agent/invoke - [PURPOSE]
  - GET /agent/reminders - [PURPOSE]
  - POST /agent/reminders/{id}/complete - [PURPOSE]
- **Status**: [WORKING/BROKEN]

### Issues
- [ISSUE]

### Recommendations
- [RECOMMENDATION]

## Agent Event Subscriptions

### Current Subscriptions
- Agent: [NAME]
  - Events: [LIST]
  - Handler: [FUNCTION]

### Missing Subscriptions
- [AGENT] needs [EVENT]

## State Management Integration

### Files Using State Manager
- [FILE]: [HOW IT'S USED]

### State Flows
- [FLOW DESCRIPTION]

## Memory Integration

### Files Using Memory
- [FILE]: [HOW IT'S USED]

### Memory Flows
- [FLOW DESCRIPTION]

## Critical Gaps

### Blocking Integration Issues
- [ISSUE]

### Missing Integrations
- [WHAT] needs to connect to [WHAT]
```

---

### Subsection 0.6: Dependency Audit

**Commands**:
```powershell
# Check Python version
python --version

# Check installed packages in each venv
.\.venv\Scripts\activate
pip list > docs\audit\venv_main_packages.txt
deactivate

# If GUI venv exists
if (Test-Path .venv_gui) {
    .\.venv_gui\Scripts\activate
    pip list > docs\audit\venv_gui_packages.txt
    deactivate
}

# Check CUDA availability
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Version: {torch.version.cuda if torch.cuda.is_available() else None}')"

# Check critical imports
python -c "import PyQt6; print('PyQt6 OK')" 2>&1
python -c "import faster_whisper; print('faster_whisper OK')" 2>&1
python -c "import cv2; print('OpenCV OK')" 2>&1
python -c "import mediapipe; print('MediaPipe OK')" 2>&1
```

**Output File**: `docs/audit/5_dependencies.md`

```markdown
# Dependencies Audit

## Python Environment
- **Version**: [VERSION]
- **Location**: [PATH]

## Virtual Environments

### Main (.venv)
- **Python**: [VERSION]
- **Key packages**: [LIST FROM pip list]
- **Issues**: [CONFLICTS/MISSING]

### GUI (.venv_gui)
- **Status**: [EXISTS/MISSING]
- **Python**: [VERSION]
- **Key packages**: [LIST]
- **Issues**: [CONFLICTS/MISSING]

## Critical Packages Status

### PyQt6
- **Installed**: [YES/NO]
- **Version**: [VERSION]
- **Issues**: [LIST]

### CUDA/PyTorch
- **CUDA available**: [YES/NO]
- **PyTorch version**: [VERSION]
- **CUDA version**: [VERSION]
- **GPU detected**: [YES/NO - MODEL]

### Vision/ML Libraries
- **OpenCV**: [VERSION]
- **MediaPipe**: [VERSION]
- **faster-whisper**: [VERSION]
- **Issues**: [LIST]

## Dependency Conflicts

### Identified Conflicts
- [PACKAGE A] vs [PACKAGE B]: [ISSUE]

### Resolution Needed
- [ACTION]

## Missing Dependencies

### Critical Missing
- [PACKAGE]: Needed for [PURPOSE]

### Recommended
- [PACKAGE]: Would enable [FEATURE]
```

---

### Phase 0 Outputs Summary

**DEV01 must create ALL these files**:

1. `docs/audit/0_repository_structure.md`
2. `docs/audit/1_gui_components.md`
3. `docs/audit/2_backend_components.md`
4. `docs/audit/3_docker_services.md`
5. `docs/audit/4_integration_points.md`
6. `docs/audit/5_dependencies.md`
7. `docs/audit/PHASE0_SUMMARY.md` (executive summary of all findings)

**PHASE0_SUMMARY.md Template**:
```markdown
# Phase 0 Audit - Executive Summary

## What Exists and Works ✅
- [COMPREHENSIVE LIST]

## What Exists But Is Broken ⚠️
- [LIST WITH SEVERITY]

## What's Missing ❌
- [LIST WITH PRIORITY]

## Critical Blocking Issues 🚨
- [MUST FIX TO PROCEED]

## Quick Wins 🎯
- [EASY FIXES WITH HIGH IMPACT]

## Phase 1-13 Adjustments Needed
- Based on audit findings, update plans

## Recommended Next Steps
1. [ACTION]
2. [ACTION]
3. [ACTION]
```

---

### Phase 0 Acceptance Criteria

- [ ] All 6 audit documents created
- [ ] Every component status verified (not assumed)
- [ ] No "probably works" - only "tested and confirmed"
- [ ] Screenshots of GUI running (if possible)
- [ ] Docker containers status confirmed
- [ ] Backend API accessibility confirmed
- [ ] Critical gaps identified and prioritized
- [ ] Handoff document created for DEV02-DEV10
- [ ] PHASE0_SUMMARY.md reviewed and approved

### Estimated Time
6-8 hours (thorough audit is critical - don't rush!)

### Commit Message
```
docs: complete Phase 0 system audit

- Repository structure documented
- GUI components verified and documented
- Backend components mapped
- Docker services status confirmed  
- Integration points identified
- Dependencies catalogued
- Critical gaps and priorities identified
```

---

## 🎯 KEY REALIZATION FOR ALL PHASES

**The GUI exists!** Therefore:

1. **Don't build GUI** - Integrate with existing `gui_main.py` and `main_window.py`
2. **Don't build STT/TTS** - They exist; wire them to backend
3. **Don't build orb** - It exists; connect to agent events
4. **Don't build webcam** - It exists; integrate Tier 0/1 vision
5. **Focus on backend** - LLM router, agents, vision processing
6. **Focus on integration** - Connect pieces that already exist

---

**[Continuing with revised Phases 1-13 that account for GUI...]**

Would you like me to continue with:
- **Part 2**: Phases 1-4 (Router, Vision Tier 0/1, Config) - Revised for GUI integration
- **Part 3**: Phases 5-8 (Tests, Voice Integration, Agents, Memory) - Revised
- **Part 4**: Phases 9-13 (PC Control, Models, Privacy, Future) - Revised

Each part will be updated to reflect that the GUI exists and needs integration, not creation.
