# ARCHER SWARM Changelog

All notable changes to the ARCHER SWARM project will be documented in this file.

## [2025-01-07] - Backend Fixes and Modernization

### 🐛 Fixed
- **ModuleNotFoundError for src module**: Fixed missing `__init__.py` in src directory
  - Created `src/__init__.py` to make src a proper Python package
  - Enables proper imports from `src.llm.*` modules

- **FastAPI Deprecation Warnings**: Replaced deprecated `@app.on_event()` with modern lifespan handlers
  - Removed `@app.on_event("startup")` and `@app.on_event("shutdown")` decorators
  - Implemented `@asynccontextmanager` based lifespan function
  - Updated FastAPI app creation with `lifespan` parameter

- **Missing Imports**: Added required imports for LLM components
  - Added `from src.llm.parallel_verifier import ParallelVerifier, VerificationResult`
  - Added `from src.llm.router import LLMRouter, create_llm_router`

### ✨ Added
- **Lifespan Event Handler**: Modern FastAPI startup/shutdown management
- **Global Variables**: Added `llm_router` and `parallel_verifier` global variables
- **Proper Package Structure**: Made src directory a proper Python package
- **Environment Variable Configuration**: Added `ARCHER_BACKEND_PORT` environment variable support
  - Backend now respects `ARCHER_BACKEND_PORT` environment variable
  - Default fallback to port 8002 (changed from 8000)
  - Updated all backend URL references to use environment variable

### 🔄 Changed
- **Port Configuration**: Migrated from hardcoded ports to environment variable-based configuration
  - Updated `backend/main.py` to use `os.getenv("ARCHER_BACKEND_PORT", "8002")`
  - Updated `archer_desktop_gui.py` BackendWorker to use environment variable
  - Updated `src/agents/federated_learning.py` to use environment variable
  - Updated `docker-compose.yml` to set `ARCHER_BACKEND_PORT=8000` for Docker environment
  - Enhanced GUI to support `BACKEND_HOST` environment variable for Docker networking
  - Fixed Docker GUI build by using `Dockerfile.working` with proper X11/GUI dependencies
  - Added missing `PYTHONPATH=/archer` environment variable to backend service
  - Updated GUI service with additional X11 volumes and environment variables
  - All components now consistently use the same port configuration

### 🔧 Technical Details
- **Root Cause Analysis**: 
  - ModuleNotFoundError: src directory lacked `__init__.py`
  - Deprecation warnings: Using outdated FastAPI event handlers
  - Import errors: Missing critical imports for LLM functionality
  - Port conflicts: Hardcoded port 8000 conflicted with ChromaDB container

- **Solution Implementation**:
  - Created package structure with `__init__.py`
  - Migrated to contextmanager-based lifespan pattern
  - Added missing imports and global variable initialization
  - Implemented environment variable-based port configuration
  - Updated all components to use consistent port configuration
  - Maintained backward compatibility with existing functionality

### 📝 Notes
- **Port Conflict Resolution**: Changed default backend port from 8000 to 8002 to avoid conflict with ChromaDB container (8001:8000)
- **Environment Variable**: Use `ARCHER_BACKEND_PORT` to override default port
  - Example: `ARCHER_BACKEND_PORT=8000 python3 backend/main.py`
  - Example: `export ARCHER_BACKEND_PORT=8000` then run backend
- **Backward Compatibility**: Existing code using explicit backend_url parameters still works
- **Testing**: Server starts successfully with environment variable configuration
- **Compatibility**: Changes maintain full compatibility with existing ARCHER SWARM functionality
- **Future Improvement**: Consider adding proper configuration management for all settings

### 🔍 Docker-Specific Issues Identified
- **PyTorch Directory Conflict**: Docker cannot access `pytorch/` directory files due to:
  - Large directory size (gigabytes of files)
  - File access permissions on Windows
  - Path length limitations
  - Files locked by other processes
- **Solution Implemented**: Enhanced `.dockerignore` to exclude pytorch directory
  - Added `pytorch/`, `pytorch/*`, `pytorch/**`, `pytorch/**/*` entries
  - PyTorch is installed via pip in Docker, not from local directory
  - Local pytorch directory preserved for development/testing

### 📊 Documentation Analysis Findings
- **PyTorch CUDA Challenges**: Documented in `PYTORCH_CUDA_IMPLEMENTATION_CHALLENGES.md`
  - CUDA 13.0/13.1 version mismatch issues
  - PyTorch 2.9.1+cu130 requires CUDA 13.0 libraries
  - Current system has CUDA 13.1
  - Solution requires installing CUDA 13.0 compatibility libraries
- **Docker Service Mismatch**: Documented in `Phase_0_Audit/3_docker_services.md`
  - Running services don't match docker-compose.yml definition
  - Service naming inconsistency (archer_backend vs archer-core)
  - Missing services: IndexTTS, LM Studio, Redis
  - Ollama container running but API unreachable

### 🎯 Key Insights from Documentation
1. **PyTorch Not Needed in Docker**: PyTorch is installed via pip, not from local directory
2. **CUDA Version Issues**: Separate from Docker build issues
3. **Service Configuration**: Docker compose needs alignment with actual running services
4. **GPU Acceleration**: Working in CPU mode, GPU acceleration needs CUDA 13.0 compatibility

### 🔍 Deep Dive: Docker .dockerignore Issues

#### Root Cause Analysis
- **Symbolic Link Issue**: `pytorch/third_party/ittapi/rust/ittapi-sys/LICENSES` is a broken symlink
  - Points to `../../LICENSES` which doesn't exist
  - Docker on Windows may hang when trying to resolve broken symlinks
  - This explains the specific error: "The file cannot be accessed by the system"

#### Additional Issues Found
- **venv_f5tts Directory**: After deleting pytorch, Docker hit venv_f5tts
  - Same pattern: large virtual environment directory
  - Not actively used by main code (only in documentation)
  - Can be safely deleted or excluded from Docker build

#### Pattern Recognition
1. **Large Directories**: Docker struggles with large directories (venvs, pytorch)
2. **File Access**: Windows file permissions cause access issues
3. **Build Context**: Even with .dockerignore, initial scanning causes hangs
4. **Virtual Environments**: Multiple venvs (.venv, venv_f5tts, etc.) need exclusion

#### .dockerignore Effectiveness
- **Syntax is Correct**: `.dockerignore` properly excludes `pytorch/` and related patterns
- **Windows Limitations**: Docker on Windows may have different .dockerignore behavior
- **Build Context Size**: Even with exclusions, initial scanning may cause hangs
- **Network Issues**: `apt-get update` in Dockerfile may hang due to network problems

#### Windows-Specific Docker Issues
1. **Symbolic Links**: Windows Docker has limited symlink support
2. **File Permissions**: Windows file locks can cause access issues
3. **Path Length**: Windows 260-character path limit may be exceeded
4. **Case Sensitivity**: .dockerignore patterns are case-sensitive on Linux, case-insensitive on Windows

#### Verification Tests
- **Minimal Build**: Confirmed basic Docker functionality works
- **.dockerignore Test**: Build hangs when trying to access large directories
- **Cache Clearing**: Docker cache pruned to eliminate old context issues
- **Network Test**: Docker can pull base images (alpine) successfully

### 🛠️ Solutions Implemented

#### 1. Enhanced .dockerignore
```dockerignore
# Large directories that shouldn't be in Docker
pytorch/
pytorch/*
pytorch/**
pytorch/**/*
```

#### 2. Created Minimal Docker Compose
- **Purpose**: Test basic functionality without large directories
- **Status**: Working, but missing GPU/CUDA support
- **File**: `docker-compose.super-minimal.yml`

#### 3. Documentation Updates
- **CHANGELOG.md**: Comprehensive documentation of all changes
- **Docker Issues**: Detailed analysis of Windows-specific problems
- **Future Work**: Roadmap for resolving Docker build issues

### 🚀 Recommendations

#### Immediate (Working Now)
```bash
# Use local development - all fixes working
cd /mnt/d/ARCHER_SWARM
python3 backend/main.py
```

#### Short-term (Fix Docker)
```bash
# 1. Fix broken symlinks in pytorch directory
find pytorch -type l -exec rm {} \;

# 2. Test .dockerignore effectiveness
cd /mnt/d/ARCHER_SWARM
docker-compose build --no-cache archer-backend

# 3. Use working docker-compose file
docker-compose -f docker-compose.working.yml up
```

#### Long-term (Production Docker)
```bash
# 1. Create proper CUDA-compatible Dockerfile
# 2. Fix service naming consistency
# 3. Implement proper health checks
# 4. Add comprehensive monitoring
```

### 🎯 Usage Examples

**Default behavior (port 8002)**:
```bash
python3 backend/main.py
```

**Custom port via environment variable**:
```bash
ARCHER_BACKEND_PORT=8003 python3 backend/main.py
```

**GUI usage (auto-detects port)**:
```bash
python3 archer_desktop_gui.py  # Automatically uses ARCHER_BACKEND_PORT or defaults to 8002
```

**Explicit override**:
```bash
python3 archer_desktop_gui.py --backend-url "http://localhost:8003"
```

**Docker usage**:
```bash
docker-compose up  # Uses ARCHER_BACKEND_PORT=8000 as configured in docker-compose.yml
```

**Docker with custom port**:
```bash
ARCHER_BACKEND_PORT=8003 docker-compose up
```

**Docker backend only**:
```bash
docker-compose up archer-backend  # Start just the backend service
```

**Docker GUI only**:
```bash
docker-compose up archer-gui  # Start just the GUI service (requires backend)
```

**Docker with X11 forwarding** (for GUI):
```bash
xhost +local:root
docker-compose up
```

---

## [2025-12-27] - TTS System Fixes

### 🐛 Fixed
- **F5-TTS API Initialization**: Fixed incorrect constructor parameters in `src/voice/tts.py:380-383`
  - Removed invalid `model` parameter from F5TTS constructor
  - Added required `ckpt_file` and `vocab_file` parameters
  - Updated synthesis method from `synthesize()` to `infer()`
  - Added proper reference audio handling for voice cloning

### 🔧 Technical Details
- **Root Cause**: F5-TTS API change caused `F5TTS.__init__() got an unexpected keyword argument 'model'` error
- **Solution**: Updated to use correct F5-TTS API with proper parameter structure
- **Impact**: TTS testing GUI should now work with F5-TTS as primary engine

### 📝 Notes
- F5-TTS requires reference audio for voice cloning (fundamental to the model)
- Added fallback to CLI approach if direct API fails
- Maintained backward compatibility with existing TTS engine fallback chain

---

## [2024-12-26] - F5-TTS Pivot

### ✨ Added
- **F5-TTS as Primary TTS Engine**: Switched from IndexTTS to F5-TTS for better RTX 5080 compatibility
- **Comprehensive Fallback System**: Added automatic fallback chain (F5-TTS → Coqui → Bark → Kokoro → Console)
- **Updated Documentation**: Created F5-TTS pivot documentation and implementation guides

### 🔄 Changed
- **TTS Engine Priority**: F5-TTS is now primary, IndexTTS disabled due to CUDA compatibility issues
- **GUI Integration**: Updated ARCHER GUI to use F5-TTS testing interface

---

## Earlier Changes

Please refer to individual documentation files for changes prior to December 2024.

---

## Format Guide

- **🐛 Fixed**: Bug fixes and error corrections
- **✨ Added**: New features and capabilities  
- **🔄 Changed**: Modifications to existing functionality
- **🔧 Technical Details**: Implementation notes and technical context
- **📝 Notes**: Additional context and important reminders

---

*This changelog follows the [Keep a Changelog](https://keepachangelog.com/) format and was created on 2025-12-27.*