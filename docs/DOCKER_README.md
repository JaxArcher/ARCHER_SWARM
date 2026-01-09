# ARCHER Containerization Guide

Based on the ARCHER Containerization Implementation Plan (26DEC2025)

## Overview

This guide provides instructions for running ARCHER in Docker containers, following the recommendations from the dependency assessment and containerization plan.

## Prerequisites

### Hardware Requirements
- NVIDIA GPU (RTX 5080 recommended)
- 256GB RAM (for large model hosting)
- 10TB Storage (for long-term memory and model weights)

### Software Requirements
- Docker (20.10+)
- NVIDIA Container Toolkit
- NVIDIA Drivers (525+)
- CUDA 11.8
- cuDNN 8.6.0

## Installation

### 1. Install Docker
```bash
# Install Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### 2. Install NVIDIA Container Toolkit
```bash
# Add NVIDIA repository
distribution=$(. /etc/os-release;echo $ID$VERSION_ID) \
   && curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add - \
   && curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

# Install NVIDIA Container Toolkit
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### 3. Verify Installation
```bash
# Test Docker
docker run hello-world

# Test NVIDIA Docker
sudo docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

## Building ARCHER Container

### Build the Docker Image
```bash
docker build -t archer:latest .
```

### Build with Docker Compose
```bash
docker-compose build
```

## Running ARCHER

### Run Full ARCHER System
```bash
docker-compose up archer
```

### Run Backend Only (Headless)
```bash
docker-compose up archer-backend
```

### Run GUI Only
```bash
docker-compose up archer-gui
```

### Run in Detached Mode
```bash
docker-compose up -d
```

## Configuration

### Environment Variables

Create a `.env` file or set environment variables:

```env
# GPU Configuration
NVIDIA_VISIBLE_DEVICES=all
NVIDIA_DRIVER_CAPABILITIES=compute,utility

# ARCHER Configuration
ENABLE_GUI=true
ENABLE_VISION=false

# Display Configuration (for GUI)
DISPLAY=:0
XVFB_WHD=1920x1080x24
```

### Ports
- **8000**: Backend API
- **7860**: Gradio GUI
- **5001**: Health Check

## Monitoring and Health Checks

### Check Container Health
```bash
docker-compose ps
```

### View Logs
```bash
docker-compose logs

# Follow logs
docker-compose logs -f
```

### Run Health Check
```bash
docker exec archer /health-check.sh
```

### Run GPU Validation
```bash
docker exec archer /gpu-validation.sh
```

## Development

### Enter Container Shell
```bash
docker exec -it archer bash
```

### Run Tests in Container
```bash
docker exec archer python -m pytest
```

### Update Dependencies
```bash
docker exec archer pip install -r requirements.txt
```

## Troubleshooting

### GPU Not Detected
1. Verify NVIDIA drivers are installed
2. Check NVIDIA Container Toolkit installation
3. Run `nvidia-smi` on host machine
4. Ensure `NVIDIA_VISIBLE_DEVICES` is set correctly

### GUI Not Displaying
1. Ensure X11 forwarding is set up
2. Check `DISPLAY` environment variable
3. Verify Xvfb is running in container
4. Try running with `XVFB_WHD=1280x720x24`

### High GPU Memory Usage
1. Check running processes with `nvidia-smi`
2. Reduce model sizes in configuration
3. Implement memory limits in docker-compose.yml

## Performance Optimization

### GPU Resource Management
```yaml
# In docker-compose.yml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

### Memory Limits
```yaml
# In docker-compose.yml
deploy:
  resources:
    limits:
      memory: 64G
```

## Deployment

### Production Deployment
```bash
# Build production image
docker build -t archer:production --target production .

# Run production container
docker run -d \
  --name archer-production \
  --restart unless-stopped \
  --gpus all \
  -p 8000:8000 \
  -p 7860:7860 \
  -p 5001:5001 \
  -e ENABLE_GUI=true \
  -e ENABLE_VISION=false \
  archer:production
```

### Scaling
For multi-container deployments, use Kubernetes or Docker Swarm with appropriate resource allocation.

## Maintenance

### Update ARCHER
```bash
# Pull latest code
git pull origin main

# Rebuild container
docker-compose build --no-cache

# Restart services
docker-compose up -d --force-recreate
```

### Cleanup
```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes
docker volume prune
```

## Security

### Best Practices
1. Use non-root user in containers
2. Regularly update base images
3. Scan for vulnerabilities
4. Use secrets management for sensitive data

### GPU Security
1. Limit GPU access to specific containers
2. Monitor GPU usage for anomalies
3. Implement resource quotas

## Migration from Non-Containerized Setup

### Step 1: Backup Configuration
```bash
cp config.yaml config.yaml.backup
cp .env .env.backup
```

### Step 2: Update Configuration
```bash
# Update environment variables for container compatibility
sed -i 's/localhost/archer-backend/g' config.yaml
```

### Step 3: Test Container
```bash
docker-compose up -d
```

### Step 4: Verify Functionality
```bash
# Test backend API
curl http://localhost:8000/health

# Test GUI
# Open browser to http://localhost:7860
```

## Architecture

### Container Architecture
```
┌─────────────────────────────────────────────────┐
│                 ARCHER Container                 │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────┐  │
│  │  Backend    │    │    GUI      │    │ ... │  │
│  │ (FastAPI)   │    │ (PyQt6)     │    │     │  │
│  └─────────────┘    └─────────────┘    └─────┘  │
│                                                 │
│  ┌───────────────────────────────────────────┐  │
│  │           Monitoring System               │  │
│  │  ┌─────────────┐    ┌─────────────────┐  │  │
│  │  │ GPU Monitor  │    │ System Monitor  │  │  │
│  │  └─────────────┘    └─────────────────┘  │  │
│  └───────────────────────────────────────────┘  │
│                                                 │
│  ┌───────────────────────────────────────────┐  │
│  │           Event Bus System                │  │
│  └───────────────────────────────────────────┘  │
│                                                 │
└─────────────────────────────────────────────────┘
```

### Network Architecture
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Client    │    │   Client    │    │   Client    │
└─────────────┘    └─────────────┘    └─────────────┘
       │                  │                  │
       ▼                  ▼                  ▼
┌─────────────────────────────────────────────────┐
│                 Load Balancer                  │
└─────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────┐
│                 ARCHER Container                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────┐  │
│  │  Backend    │    │    GUI      │    │ ... │  │
│  │  (Port 8000)│    │ (Port 7860) │    │     │  │
│  └─────────────┘    └─────────────┘    └─────┘  │
└─────────────────────────────────────────────────┘
```

## Support

### Getting Help
1. Check logs: `docker-compose logs`
2. Review documentation
3. Check GPU status: `nvidia-smi`
4. Verify container health: `docker ps`

### Common Issues
- **CUDA errors**: Verify driver compatibility
- **Port conflicts**: Check port mappings
- **Memory issues**: Adjust resource limits
- **GUI display issues**: Verify X11 forwarding

## References

- [NVIDIA Container Toolkit Documentation](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)
- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [CUDA Documentation](https://docs.nvidia.com/cuda/)

## Implementation Status

✅ **Completed**:
- Docker infrastructure with unified base image
- Xvfb integration for GUI containers
- GPU resource management
- Monitoring and health check systems
- Dependency consolidation
- Platform abstraction improvements

🚧 **In Progress**:
- Full container migration testing
- Performance benchmarking
- Documentation updates

📋 **Planned**:
- Kubernetes deployment templates
- Helm charts for production
- CI/CD pipeline integration
- Automated testing in containers