# ARCHER Containerized Deployment

This guide provides a containerized solution to run ARCHER without host dependency conflicts.

## Why Containerization?

- **Avoids pip install issues** on Windows hosts
- **Isolated environment** with all dependencies pre-installed
- **GPU acceleration** through Docker NVIDIA runtime
- **Easy deployment** and scaling

## Prerequisites

1. **Docker Desktop** installed and running
2. **NVIDIA GPU** (optional, but recommended for performance)
3. **NVIDIA Container Toolkit** (for GPU support)

## Quick Start

### Windows (PowerShell)
```powershell
# Run the containerized launcher
.\launch_containerized.ps1
```

### Windows (Command Prompt)
```batch
# Run the containerized launcher
launch_containerized.bat
```

### Linux/Mac
```bash
# Run the containerized launcher
docker-compose -f docker-compose.working.yml up -d
```

## What Gets Started

The containerized deployment starts:

1. **Ollama** (port 11434) - Local LLM server
2. **ChromaDB** (port 8001) - Vector database
3. **ARCHER Backend** (port 8000) - FastAPI server with LLM integration
4. **ARCHER GUI** (port 7860) - Desktop interface

## Accessing ARCHER

Once running, access ARCHER through:

- **Web GUI**: http://localhost:7860
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Container Details

### Images Used
- **Ollama**: `ollama/ollama:latest`
- **ChromaDB**: `chromadb/chroma:latest`
- **ARCHER**: Custom build with CUDA 12.1 + Python dependencies

### Key Features
- **CUDA 12.1** support for modern GPUs
- **PyTorch 2.1.0** with GPU acceleration
- **All dependencies** pre-installed and tested
- **Volume mounts** for data persistence

## Troubleshooting

### Services Not Starting
```bash
# Check container status
docker ps -a

# View logs
docker-compose -f docker-compose.working.yml logs

# Rebuild containers
docker-compose -f docker-compose.working.yml build --no-cache
```

### GPU Not Detected
```bash
# Verify NVIDIA runtime
docker info | findstr nvidia

# Check GPU in container
docker exec archer-backend nvidia-smi
```

### Port Conflicts
If ports are already in use:
```bash
# Stop conflicting services
docker-compose -f docker-compose.working.yml down

# Or change ports in docker-compose.working.yml
```

## Development

To modify the container:

1. Edit `Dockerfile.working`
2. Edit `docker-compose.working.yml`
3. Rebuild: `docker-compose -f docker-compose.working.yml build`

## Stopping ARCHER

```bash
# Stop all services
docker-compose -f docker-compose.working.yml down

# Stop and remove volumes
docker-compose -f docker-compose.working.yml down -v
```

## Benefits Over Host Installation

| Aspect | Host Installation | Containerized |
|--------|------------------|---------------|
| Dependencies | Manual pip installs | Pre-built images |
| Conflicts | Version conflicts | Isolated environments |
| GPU Support | Complex setup | NVIDIA runtime |
| Portability | Host-specific | Cross-platform |
| Updates | Manual management | Image updates |

This containerized approach provides a reliable, conflict-free way to run ARCHER with full GPU acceleration.