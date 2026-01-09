# ARCHER ARCHITECTURE EXPLANATION - 07 JAN 2025

## Table of Contents
1. [Project Overview](#project-overview)
2. [Core Components](#core-components)
3. [GUI System](#gui-system)
4. [LLM (Language Model) Services](#llm-language-model-services)
5. [TTS (Text-to-Speech) Services](#tts-text-to-speech-services)
6. [Docker Integration](#docker-integration)
7. [Component Connections](#component-connections)
8. [Root Directory Files Analysis](#root-directory-files-analysis)
9. [Architecture Diagram](#architecture-diagram)

## Project Overview

ARCHER (Advanced Responsive Computing Helper) is a sophisticated voice assistant system with a desktop GUI interface. The project integrates multiple AI technologies including:

- **GUI**: PyQt6-based four-quadrant desktop application
- **LLM**: Language models for natural language understanding and generation
- **TTS**: Text-to-speech for voice output
- **Docker**: Containerized deployment for easy setup and scalability

## Core Components

### 1. GUI System

**Main File**: `archer_desktop_gui.py`

The GUI is built using PyQt6 and features a four-quadrant layout:

- **Top-left**: Webcam feed display
- **Bottom-left**: Console for system logs and responses
- **Top-right**: Animated orb showing ARCHER's state (idle, listening, thinking, speaking)
- **Bottom-right**: Canvas for charts and visualizations

**Key Classes**:
- `WebcamWidget`: Handles live webcam feed
- `OrbWidget`: Animated 3D orb representing ARCHER's state
- `ConsoleWidget`: System logs and responses display
- `CanvasWidget`: Charts and visualizations display
- `BackendWorker`: Handles communication with backend services
- `ARCHER_GUI`: Main application window

**Functionality**:
- User input via text or voice
- Real-time status updates
- TTS testing interface
- Backend communication

### 2. LLM (Language Model) Services

**Main File**: `backend/main.py`

The LLM system uses a dual-backend approach:

**Primary (GPU)**: Ollama with Llama3.1:8b model
- URL: `http://localhost:11434`
- Optimized for active conversation tasks

**Fallback (CPU)**: LM Studio with Llama-3.2-1b-instruct model
- URL: `http://169.254.123.237:1234/v1`
- Used for passive/observer tasks

**Key Features**:
- **Parallel Verification**: Runs GPU and CPU models in parallel for response verification
- **Intent Detection**: Rule-based system for detecting user intents (PC control, reminders, etc.)
- **Memory Integration**: Optional mem0 memory client for conversation history
- **FastAPI Backend**: REST API endpoints for GUI communication

**Main Endpoints**:
- `/agent/invoke`: Main conversation endpoint
- `/agent/log_passive`: Passive observation logging
- `/agent/reminders`: Reminder management
- `/llm/generate`: Direct LLM response generation

### 3. TTS (Text-to-Speech) Services

**Main File**: `src/voice/tts.py`

The TTS system supports multiple engines with fallback capabilities:

**Available Engines**:
1. **Chatterbox TTS**: Primary Docker-based engine
2. **Coqui TTS**: Fallback engine using TTS library
3. **Index TTS**: Available via Docker
4. **F5 TTS**: Temporarily disabled due to conflicts

**Key Classes**:
- `TTSEngine`: Enum of available TTS engines
- `TTSConfig`: Configuration for TTS engines
- `TTSManager`: Main TTS management class

**Functionality**:
- Engine switching and fallback
- Audio generation and playback
- Voice cloning capabilities (F5-TTS)
- Docker container integration

### 4. Docker Integration

**Configuration Files**:
- `docker-compose.yml`: Main Docker Compose configuration
- `Dockerfile`: Base image configuration

**Services**:
1. **ollama**: LLM service with GPU support
2. **chroma**: Vector database for embeddings
3. **archer-backend**: FastAPI backend service
4. **archer-gui**: PyQt6 GUI application

**Key Features**:
- **GPU Support**: NVIDIA CUDA integration
- **Volume Mounting**: Persistent data storage
- **Network Configuration**: Service-to-service communication
- **Health Checks**: Service monitoring

## Component Connections

### GUI ↔ Backend Communication

```
GUI (PyQt6) → HTTP POST → Backend (FastAPI) → LLM Processing → HTTP Response → GUI
```

The GUI communicates with the backend via HTTP requests to the `/agent/invoke` endpoint. The backend processes the request using the LLM services and returns a response.

### Backend ↔ LLM Communication

```
Backend → Ollama (GPU) → Response
      ↓
      → LM Studio (CPU) → Fallback Response
```

The backend uses a dual-LLM approach with Ollama as primary and LM Studio as fallback.

### Backend ↔ TTS Communication

```
Backend → TTS Manager → Chatterbox TTS → Audio Output
                     ↓
                     → Coqui TTS → Fallback Audio
```

The backend sends text to the TTS manager, which routes to the appropriate TTS engine.

### Docker Service Communication

```
archer-gui → HTTP → archer-backend → HTTP → ollama
                        ↓
                        → chroma
```

All services communicate via HTTP within the Docker network.

## Root Directory Files Analysis

### Essential Files

1. **`.env`**: Environment configuration (API keys, URLs, settings)
2. **`.env.example`**: Example environment configuration
3. **`docker-compose.yml`**: Docker Compose configuration
4. **`Dockerfile`**: Base Docker image configuration
5. **`archer_desktop_gui.py`**: Main GUI application
6. **`requirements.txt`**: Python dependencies
7. **`README.md`**: Project documentation
8. **`CHANGELOG.md`**: Project changes and updates

### Development/Backup Files

1. **`archer_desktop_gui.py.backup`**: GUI backup
2. **`Dockerfile.enhanced`**: Enhanced Dockerfile (alternative)
3. **`Dockerfile.working`**: Working Dockerfile (alternative)
4. **`FIX_LLM_CONNECTION.py`**: LLM connection fix script
5. **`backend.log`**: Backend log file
6. **`backend_structure.txt`**: Backend structure notes

### Data Files

1. **`LOGO.png`**: Project logo
2. **`baseline_profile.json`**: Performance baseline
3. **`behavioral_data.db`**: Behavioral data database
4. **`federated_config.json`**: Federated configuration
5. **`federated_state.json`**: Federated state
6. **`project_state.json`**: Project state information

### Test Files

1. **`test_*.wav`**: Audio test files
2. **`test_snapshot.jpg`**: Test image
3. **`synthetic_test.wav`**: Synthetic audio test

### Configuration Files

1. **`.dockerignore`**: Docker ignore patterns
2. **`.gitattributes`**: Git attributes
3. **`.gitignore`**: Git ignore patterns
4. **`.gitmodules`**: Git submodules
5. **`wake_word_config.yaml`**: Wake word configuration

### Script Files

1. **`launch_archer.sh`**: Launch script
2. **`launch_archer_complete.sh`**: Complete launch script
3. **`capture_launch_logs.sh`**: Log capture script
4. **`test_f5tts_direct.sh`**: F5TTS test script

### Directory Structure

- **`Archives/`**: Archived/backup files
- **`assets/`**: Project assets
- **`backend/`**: Backend services
- **`config/`**: Configuration files
- **`data/`**: Data files
- **`docker/`**: Docker configuration
- **`gui/`**: GUI components
- **`index-tts/`**: Index TTS implementation
- **`kubernetes/`**: Kubernetes configuration
- **`logs/`**: Log files
- **`models/`**: ML models
- **`modules/`**: Python modules
- **`nginx/`**: Nginx configuration
- **`scripts/`**: Utility scripts
- **`src/`**: Source code
- **`tests/`**: Test files

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ARCHER ARCHITECTURE                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────┐    ┌─────────────┐    ┌───────────────────────────┐  │
│  │   GUI       │    │  Backend    │    │      LLM Services        │  │
│  │ (PyQt6)     │◄──►│ (FastAPI)   │◄──►│   ┌─────────┐  ┌─────────┐  │  │
│  └─────────────┘    └─────────────┘    │  │Ollama  │  │LM Studio│  │  │
│                                      │  │ (GPU)   │  │ (CPU)    │  │  │
│  ┌─────────────┐    ┌─────────────┐    └──┴─────────┴──┴─────────┘  │  │
│  │  TTS        │    │  Docker     │                                │  │
│  │  Services   │◄──►│  Services   │                                │  │
│  └─────────────┘    └─────────────┘                                │  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## Key Workflows

### 1. User Interaction Flow

1. User speaks or types input in GUI
2. GUI sends request to backend via HTTP POST
3. Backend processes request using LLM services
4. Backend sends response back to GUI
5. GUI displays response and triggers TTS
6. TTS generates and plays audio response

### 2. LLM Processing Flow

1. Backend receives user request
2. Intent detection identifies user intent
3. Parallel verification runs GPU and CPU models
4. Primary response sent immediately to GUI
5. Verification completes and sends correction if needed
6. Response logged to memory system

### 3. TTS Processing Flow

1. Backend sends text to TTS manager
2. TTS manager selects appropriate engine
3. Engine generates audio file
4. Audio file played through system audio
5. Temporary files cleaned up

## Technical Details

### GUI Implementation

- **Framework**: PyQt6
- **Layout**: Four-quadrant design
- **Features**: Webcam integration, animated orb, console logging, canvas display
- **Communication**: HTTP with backend, direct TTS integration

### Backend Implementation

- **Framework**: FastAPI
- **LLM Integration**: Ollama (primary), LM Studio (fallback)
- **Features**: Intent detection, parallel verification, memory integration
- **Endpoints**: REST API for GUI communication

### TTS Implementation

- **Engines**: Chatterbox (primary), Coqui (fallback), Index TTS
- **Features**: Engine switching, audio generation, playback
- **Integration**: Direct from GUI and backend

### Docker Implementation

- **Services**: ollama, chroma, archer-backend, archer-gui
- **Networking**: Internal Docker network communication
- **GPU Support**: NVIDIA CUDA integration
- **Persistence**: Volume mounting for data storage

## Conclusion

ARCHER is a sophisticated voice assistant system with a modular architecture that separates GUI, LLM, TTS, and Docker components. The system is designed for flexibility with multiple fallback options and containerized deployment for easy setup and scalability.

The architecture supports:
- Multiple LLM backends with automatic fallback
- Multiple TTS engines with fallback capabilities
- Containerized deployment for easy setup
- Modular design for component replacement
- Comprehensive logging and monitoring

This documentation provides a complete overview of the ARCHER architecture as of January 7, 2025, explaining the function of each component and their interconnections.