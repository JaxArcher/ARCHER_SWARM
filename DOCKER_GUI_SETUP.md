# ARCHER Hybrid Setup: Docker Backend + Host GUI

## 🎯 Overview

This setup runs the ARCHER backend services in Docker containers while running the PyQt GUI directly on the host machine. This is the recommended approach for desktop applications as it avoids complex X11 forwarding issues in Docker.

## 🚀 Quick Start

### 1. Start Docker Backend Services

```bash
# Start all backend services
docker compose up -d

# Verify services are running
docker ps
```

### 2. Run PyQt GUI on Host

```bash
# Make sure you have PyQt6 installed
pip install PyQt6 pyqt6-qt6 pydantic python-dotenv psutil

# Run the GUI
./run_gui_host.sh
```

## 📋 Architecture

```
┌─────────────────────────────────────────────────────┐
│                 HOST MACHINE (WSL2)                 │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌─────────────┐    HTTP/REST    ┌─────────────┐  │
│  │  PyQt GUI   │ ──────────────▶ │  Backend   │  │
│  │ (Host)      │                │ (Container)│  │
│  └─────────────┘                └─────────────┘  │
│          ▲                                      │
│          │                                      │
│  ┌─────────────┐    HTTP/REST    │              │
│  │  Ollama     │ ◀──────────────┘              │
│  │ (Container) │                                │
│  └─────────────┘                                │
│          ▲                                      │
│          │                                      │
│  ┌─────────────┐                                │
│  │  ChromaDB   │                                │
│  │ (Container) │                                │
│  └─────────────┘                                │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## 🐳 Docker Services

### Running Containers:

- **archer-backend**: Main backend API (port 8000)
- **archer-chroma**: Vector database (port 8001)
- **archer-ollama**: LLM service (port 11434)
- **chatterbox**: TTS service (port 5500)

### Service URLs:

- Backend API: `http://localhost:8000`
- ChromaDB: `http://localhost:8001`
- Ollama: `http://localhost:11434`
- TTS: `http://localhost:5500`

## 🖥️ PyQt GUI Setup

### Requirements

```bash
pip install PyQt6 pyqt6-qt6 pydantic python-dotenv psutil
```

### Environment Variables

The GUI automatically connects to the Docker services using these environment variables:

```bash
export OLLAMA_HOST="http://localhost:11434"
export CHROMA_HOST="http://localhost:8001"  
export BACKEND_HOST="http://localhost:8000"
export PYTHONPATH="$(pwd):$PYTHONPATH"
```

### Running the GUI

```bash
# Method 1: Using the launch script
./run_gui_host.sh

# Method 2: Direct Python execution
python3 src/ui/archer_gui.py
```

## 🔧 Troubleshooting

### X11 Display Issues

If you get X11 display errors:

```bash
# Allow local X11 connections
xhost +local:root

# Set display variable
export DISPLAY=:0
```

### PyQt6 Installation Issues

If you get PyQt6 installation errors in Ubuntu:

```bash
# Install system dependencies first
sudo apt-get install -y python3-pyqt6 pyqt6-dev-tools

# Then install Python package
pip install PyQt6
```

### Docker Container Issues

```bash
# Check container logs
docker logs archer-backend

# Restart containers
docker compose restart

# Rebuild containers
docker compose build --no-cache
docker compose up -d
```

## 🛠️ Development Workflow

### 1. Start Development

```bash
# Start backend services
docker compose up -d

# Run GUI in development mode
python3 src/ui/archer_gui.py
```

### 2. Make Changes

- Modify GUI code in `src/ui/archer_gui.py`
- Changes take effect immediately (no restart needed)

### 3. Test Backend Changes

```bash
# Rebuild backend container
docker compose build archer-backend
docker compose up -d --force-recreate archer-backend
```

## 🎨 GUI Features

The PyQt GUI includes:

- **Input Field**: For user queries
- **4 Quadrants Display**: Visual data organization
- **3D Orb Animation**: Interactive visualization
- **Live Transcription**: Real-time text display
- **Event Bus Integration**: System-wide event handling

## 🔄 Switching Between Modes

### Docker-only Mode (Web GUI)

If you want to use the web-based Gradio GUI instead:

```bash
# Uncomment the archer-gui service in docker-compose.yml
# Use the original Dockerfile (not Dockerfile.gui)
# Run: docker compose up -d archer-gui
```

### Hybrid Mode (Recommended)

```bash
# Keep the current setup
# Run GUI on host, backend in containers
./run_gui_host.sh
```

## 📦 Files

- `docker-compose.yml`: Docker service configuration
- `Dockerfile`: Backend container build
- `Dockerfile.gui`: PyQt GUI container build (alternative)
- `run_gui_host.sh`: Host GUI launcher script
- `src/ui/archer_gui.py`: Main PyQt GUI application

## 🚨 Important Notes

1. **X11 Forwarding**: Must be properly configured for GUI display
2. **Docker Network**: Containers use `archer_swarm_default` network
3. **Port Conflicts**: Ensure no other services use ports 8000, 8001, 11434, 5500
4. **GPU Access**: Backend containers have NVIDIA GPU access configured

## 🎯 Benefits of Hybrid Approach

✅ **Better GUI Performance**: No X11 forwarding overhead
✅ **Easier Development**: Direct access to GUI code
✅ **Simpler Debugging**: Full stack traces and error messages
✅ **Native Integration**: Better host system integration
✅ **No Docker Complexity**: Avoids X11, OpenGL, and display issues

This setup provides the best of both worlds: containerized backend services with a native desktop GUI experience.