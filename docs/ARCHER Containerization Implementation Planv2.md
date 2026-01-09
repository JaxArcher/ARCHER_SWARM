# ARCHER Containerization Implementation Plan v2

## Executive Summary

This document provides a comprehensive, step-by-step implementation plan for containerizing the ARCHER AI system based on the original assessment and additional requirements. This plan builds upon the successful implementation of the initial containerization strategy and provides detailed instructions for deployment, testing, and maintenance.

## Table of Contents

1. [Prerequisites and Preparation](#prerequisites-and-preparation)
2. [Dependency Installation](#dependency-installation)
3. [Container Build and Test](#container-build-and-test)
4. [Performance Benchmarking](#performance-benchmarking)
5. [Production Deployment](#production-deployment)
6. [CI/CD Integration](#cicd-integration)
7. [Monitoring and Maintenance](#monitoring-and-maintenance)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Security Considerations](#security-considerations)
10. [Rollback and Recovery](#rollback-and-recovery)

## Prerequisites and Preparation

### System Requirements

**Hardware:**
- NVIDIA GPU (RTX 5080 recommended)
- 256GB RAM minimum
- 10TB storage (SSD recommended)
- 1Gbps+ network connectivity

**Software:**
- Ubuntu 22.04 LTS (recommended)
- Docker 20.10+
- NVIDIA Container Toolkit
- NVIDIA Drivers 525+
- CUDA 11.8
- cuDNN 8.6.0

### Pre-Installation Checklist

```bash
# Check system information
uname -a
lscpu
free -h
df -h

# Check GPU information
nvidia-smi
nvcc --version

# Check Docker installation
docker --version
docker-compose --version

# Check Python version
python3 --version
pip3 --version
```

### Network Configuration

```bash
# Configure firewall (if needed)
sudo ufw allow 8000/tcp   # Backend API
sudo ufw allow 7860/tcp   # Gradio GUI
sudo ufw allow 5001/tcp   # Health Check
sudo ufw enable

# Configure Docker network
sudo systemctl restart docker
```

## Dependency Installation

### Step 1: Install System Dependencies

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install build tools
sudo apt-get install -y build-essential git wget curl 
                       libgl1 libglib2.0-0 libsm6 libxrender1 
                       libxext6 libfontconfig1 libfreetype6 
                       xvfb ffmpeg libasound2 libportaudio2 
                       libportaudiocpp0 pulseaudio

# Install Python dependencies
sudo apt-get install -y python3 python3-pip python3-venv python3-dev
```

### Step 2: Install NVIDIA Container Toolkit

```bash
# Add NVIDIA repository
distribution=$(. /etc/os-release;echo $ID$VERSION_ID) \
   && curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add - \
   && curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

# Install NVIDIA Container Toolkit
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# Verify installation
sudo docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

### Step 3: Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install --upgrade pip
pip install -r requirements.txt

# Install PyTorch with CUDA (if not in requirements)
pip install torch==2.0.1+cu118 torchaudio==2.0.1+cu118 \
    --extra-index-url https://download.pytorch.org/whl/cu118

# Verify PyTorch CUDA
python3 -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

### Step 4: Install Optional Dependencies

```bash
# For development
pip install black isort flake8 mypy

# For monitoring
pip install psutil GPUtil

# For TTS (if needed)
# pip install indextts coqui-ai/tts bark
```

## Container Build and Test

### Step 1: Build Docker Image

```bash
# Build with cache (faster)
docker build -t archer:latest .

# Build without cache (clean build)
docker build --no-cache -t archer:latest .

# Build with specific tag
docker build -t archer:2.0.1 -t archer:latest .
```

### Step 2: Test GPU Validation

```bash
# Run GPU validation in container
docker run --rm --gpus all archer:latest /gpu-validation.sh

# Expected output:
# ✅ nvidia-smi found
# ✅ CUDA is available in PyTorch
# ✅ IndexTTS validation passed
# ✅ All GPU validation checks passed
```

### Step 3: Test Health Check

```bash
# Run health check
docker run --rm --gpus all archer:latest /health-check.sh

# Expected output:
# ✅ ARCHER main process is running
# ✅ Xvfb is running
# ✅ GPU drivers available
# ✅ ARCHER container is healthy
```

### Step 4: Test Basic Functionality

```bash
# Test Python environment
docker run --rm archer:latest python -c "
import sys
print('Python version:', sys.version)
import torch
print('PyTorch version:', torch.__version__)
print('CUDA available:', torch.cuda.is_available())
"

# Test imports
docker run --rm archer:latest python -c "
from src.ui.archer_gui import ARCHERGUI
from src.response_handler import ResponseHandler
print('✅ All imports successful')
"
```

### Step 5: Test Docker Compose

```bash
# Build all services
docker-compose build

# Test backend service
docker-compose up archer-backend

# Test GUI service (in another terminal)
docker-compose up archer-gui

# Test full system
docker-compose up
```

## Performance Benchmarking

### Step 1: GPU Performance Test

```bash
# Test PyTorch GPU performance
docker run --rm --gpus all archer:latest python -c "
import torch
import time

# Test tensor operations
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
x = torch.randn(1000, 1000, device=device)
y = torch.randn(1000, 1000, device=device)

start = time.time()
result = torch.matmul(x, y)
elapsed = time.time() - start

print(f'Matrix multiplication (1000x1000) on {device}: {elapsed:.4f}s')
print(f'Result shape: {result.shape}')
print(f'Result device: {result.device}')
"

# Expected: GPU should be significantly faster than CPU
```

### Step 2: Memory Usage Test

```bash
# Test GPU memory allocation
docker run --rm --gpus all archer:latest python -c "
import torch
import psutil

# Get initial memory
initial_mem = torch.cuda.memory_allocated()
print(f'Initial GPU memory: {initial_mem / 1024**2:.2f} MB')

# Allocate large tensor
x = torch.randn(10000, 10000, device='cuda')
allocated_mem = torch.cuda.memory_allocated()
print(f'Allocated GPU memory: {allocated_mem / 1024**2:.2f} MB')

# Check system memory
system_mem = psutil.virtual_memory()
print(f'System memory used: {system_mem.used / 1024**2:.2f} MB')
print(f'System memory total: {system_mem.total / 1024**2:.2f} MB')
"
```

### Step 3: Monitoring System Test

```bash
# Test GPU monitoring
docker run --rm --gpus all archer:latest python -c "
from src.monitoring.gpu_monitor import GPUMonitor
import time

monitor = GPUMonitor(interval=1.0)
monitor.start()

try:
    time.sleep(5)
    stats = monitor.get_gpu_stats()
    print('GPU Stats:', stats)
finally:
    monitor.stop()
"

# Test system monitoring
docker run --rm archer:latest python -c "
from src.monitoring.system_monitor import SystemMonitor
import time

monitor = SystemMonitor(interval=2.0)
monitor.start()

try:
    time.sleep(5)
    stats = monitor.get_system_stats()
    print('System Stats:', stats)
finally:
    monitor.stop()
"
```

### Step 4: Network Performance Test

```bash
# Test backend API response time
docker-compose up -d archer-backend

# Wait for backend to start
sleep 10

# Test API endpoint
start=$(date +%s.%N)
response=$(curl -s http://localhost:8000/health)
end=$(date +%s.%N)

elapsed=$(echo "$end - $start" | bc)
echo "API Response Time: ${elapsed} seconds"
echo "Response: $response"
```

## Production Deployment

### Step 1: Configure Production Environment

```bash
# Create production configuration
cp .env .env.prod

# Edit .env.prod with production settings
nano .env.prod

# Example production settings:
ENABLE_GUI=true
ENABLE_VISION=false
LOG_LEVEL=INFO
MAX_WORKERS=4
TIMEOUT=30
```

### Step 2: Create Production Docker Compose

```bash
# Create docker-compose.prod.yml
cp docker-compose.yml docker-compose.prod.yml

# Modify for production (example changes):
# - Remove debug ports
# - Add resource limits
# - Configure proper logging
# - Set restart policies
# - Add health checks

nano docker-compose.prod.yml
```

### Step 3: Deploy with Docker Compose

```bash
# Start production services
docker-compose -f docker-compose.prod.yml up -d

# Verify services
docker-compose -f docker-compose.prod.yml ps

# Check logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Step 4: Configure Reverse Proxy (Optional)

```bash
# Install Nginx
sudo apt-get install -y nginx

# Create ARCHER configuration
sudo nano /etc/nginx/sites-available/archer

# Example configuration:
server {
    listen 80;
    server_name archer.yourdomain.com;

    location / {
        proxy_pass http://localhost:7860;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Enable configuration
sudo ln -s /etc/nginx/sites-available/archer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 5: Configure SSL (Optional)

```bash
# Install Certbot
sudo apt-get install -y certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d archer.yourdomain.com

# Configure auto-renewal
sudo certbot renew --dry-run
```

## CI/CD Integration

### Step 1: GitHub Actions Workflow

```yaml
# Create .github/workflows/docker-build.yml
name: Docker Build and Test

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v1
    
    - name: Login to Docker Hub
      if: github.ref == 'refs/heads/main'
      uses: docker/login-action@v1
      with:
        username: ${{ secrets.DOCKER_HUB_USERNAME }}
        password: ${{ secrets.DOCKER_HUB_TOKEN }}
    
    - name: Build and push
      uses: docker/build-push-action@v2
      with:
        context: .
        push: ${{ github.ref == 'refs/heads/main' }}
        tags: yourusername/archer:latest,yourusername/archer:${{ github.sha }}
    
    - name: Run tests
      run: |
        docker run --rm yourusername/archer:latest python test_gui_llm_simple.py
```

### Step 2: Docker Hub Configuration

```bash
# Login to Docker Hub
docker login

# Tag and push image
docker tag archer:latest yourusername/archer:latest
docker push yourusername/archer:latest

# Tag with version
docker tag archer:latest yourusername/archer:2.0.1
docker push yourusername/archer:2.0.1
```

### Step 3: Automated Deployment

```bash
# Example deployment script (deploy.sh)
#!/bin/bash

# Pull latest image
docker pull yourusername/archer:latest

# Stop existing containers
docker-compose -f docker-compose.prod.yml down

# Start new containers
docker-compose -f docker-compose.prod.yml up -d

# Cleanup
docker system prune -f
```

## Monitoring and Maintenance

### Step 1: Monitoring Setup

```bash
# Install monitoring tools
sudo apt-get install -y prometheus node_exporter

# Configure Prometheus
sudo nano /etc/prometheus/prometheus.yml

# Add Docker monitoring
scrape_configs:
  - job_name: 'docker'
    static_configs:
      - targets: ['localhost:9323']

# Restart services
sudo systemctl restart prometheus
sudo systemctl restart node_exporter
```

### Step 2: Log Management

```bash
# Configure log rotation
sudo nano /etc/logrotate.d/archer

# Example configuration:
/var/log/archer/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 root root
}
```

### Step 3: Backup Strategy

```bash
# Database backup (if applicable)
docker exec archer-backend python -c "
# Add your database backup code here
# Example: backup_database()
"

# Configuration backup
cp config.yaml config.yaml.$(date +%Y%m%d)
tar czvf archer_config_$(date +%Y%m%d).tar.gz config.yaml .env

# Docker volume backup
docker run --rm -v archer_data:/volume -v $(pwd):/backup alpine 
  tar czvf /backup/archer_data_$(date +%Y%m%d).tar.gz /volume
```

### Step 4: Update Procedure

```bash
# Safe update procedure
./deploy.sh

# Verify deployment
docker-compose -f docker-compose.prod.yml ps
curl -s http://localhost:8000/health

# Rollback procedure (if needed)
docker-compose -f docker-compose.prod.yml down
docker run -d --name archer yourusername/archer:2.0.0
```

## Troubleshooting Guide

### Common Issues and Solutions

**Issue: CUDA not available in container**
```bash
# Solution 1: Verify NVIDIA Container Toolkit
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# Solution 2: Check container GPU access
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi

# Solution 3: Verify Docker GPU configuration
sudo nano /etc/docker/daemon.json
# Add:
{
  "default-runtime": "nvidia",
  "runtimes": {
    "nvidia": {
      "path": "nvidia-container-runtime",
      "runtimeArgs": []
    }
  }
}
```

**Issue: GUI not displaying in container**
```bash
# Solution 1: Enable X11 forwarding
xhost +local:root

# Solution 2: Verify DISPLAY variable
echo $DISPLAY
docker run -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix archer:latest

# Solution 3: Check Xvfb configuration
docker exec -it archer ps aux | grep Xvfb
```

**Issue: High GPU memory usage**
```bash
# Solution 1: Monitor GPU processes
nvidia-smi

# Solution 2: Add memory limits to docker-compose.yml
deploy:
  resources:
    limits:
      memory: 32G

# Solution 3: Optimize model loading
# Reduce batch sizes or use smaller models
```

**Issue: Container fails to start**
```bash
# Solution 1: Check logs
docker logs archer

# Solution 2: Verify dependencies
pip freeze

# Solution 3: Test basic functionality
docker run --rm archer:latest python -c "import torch; print(torch.cuda.is_available())"
```

**Issue: API not responding**
```bash
# Solution 1: Check container health
docker ps

# Solution 2: Test API endpoint
curl http://localhost:8000/health

# Solution 3: Check backend logs
docker logs archer-backend
```

## Security Considerations

### Container Security Best Practices

```bash
# 1. Use non-root user
USER archer

# 2. Regular updates
docker pull yourusername/archer:latest

# 3. Scan for vulnerabilities
docker scan archer:latest

# 4. Limit capabilities
--cap-drop=ALL --cap-add=NET_BIND_SERVICE
```

### Network Security

```bash
# 1. Use firewall
sudo ufw allow 8000/tcp
sudo ufw enable

# 2. Network isolation
networks:
  archer_net:
    driver: bridge
    internal: true

# 3. Use HTTPS
# Configure reverse proxy with SSL
```

### Data Security

```bash
# 1. Encrypt sensitive data
# Use environment variables for secrets

# 2. Volume encryption
# Use encrypted volumes for sensitive data

# 3. Regular backups
# Implement automated backup strategy
```

## Rollback and Recovery

### Rollback Procedures

```bash
# 1. Tag previous working version
docker tag archer:2.0.0 archer:rollback

# 2. Quick rollback
docker-compose -f docker-compose.prod.yml down
docker run -d --name archer archer:rollback

# 3. Database rollback (if needed)
# Restore from backup
docker exec archer python restore_backup.py
```

### Recovery Procedures

```bash
# 1. Container recovery
docker restart archer

# 2. Data recovery
# Restore from latest backup
docker cp backup.tar.gz archer:/restore.tar.gz
docker exec archer tar xzvf /restore.tar.gz

# 3. Full system recovery
# Rebuild from known good state
git checkout v2.0.0
docker build -t archer:recovery .
docker run -d --name archer archer:recovery
```

### Disaster Recovery Plan

```bash
# 1. Regular backups
# Automated daily backups

# 2. Offsite storage
# Store backups in cloud storage

# 3. Recovery testing
# Regularly test recovery procedures

# 4. Documentation
# Keep recovery procedures up to date
```

## Performance Optimization

### GPU Optimization

```bash
# 1. Batch processing
# Optimize tensor operations

# 2. Memory management
# Use torch.cuda.empty_cache()

# 3. Mixed precision
torch.set_default_dtype(torch.float16)
```

### Container Optimization

```bash
# 1. Multi-stage builds
FROM nvidia/cuda:11.8.0-base-ubuntu22.04 as builder
# Build dependencies

FROM nvidia/cuda:11.8.0-runtime-ubuntu22.04
# Runtime only

# 2. Layer caching
# Order Dockerfile for optimal caching

# 3. Image size reduction
# Remove unnecessary packages
```

### Resource Management

```bash
# 1. CPU limits
cpu_shares: 1024
cpu_quota: 50000

# 2. Memory limits
mem_limit: 32g

# 3. GPU limits
devices:
  - driver: nvidia
    count: 1
    capabilities: [gpu]
```

## Success Criteria

### Minimum Viable Implementation
- ✅ Docker container builds successfully
- ✅ GPU validation passes
- ✅ Health checks return healthy status
- ✅ Basic functionality works in container
- ✅ Monitoring systems operational

### Full Production Readiness
- ✅ All services start automatically
- ✅ Performance meets requirements
- ✅ Monitoring and alerts configured
- ✅ Backup and recovery tested
- ✅ Security measures implemented
- ✅ Documentation complete

### Performance Targets
- GPU utilization: <90% average
- Memory usage: <80% of available
- Response time: <500ms for API calls
- Startup time: <30 seconds
- Uptime: 99.9% availability

## Timeline

### Phase 1: Implementation (1-2 weeks)
- ✅ Containerization infrastructure
- ✅ Dependency management
- ✅ Basic testing
- ✅ Documentation

### Phase 2: Testing (1 week)
- Performance benchmarking
- Stress testing
- Security testing
- User acceptance testing

### Phase 3: Deployment (1 week)
- Staging environment setup
- Production deployment
- Monitoring configuration
- User training

### Phase 4: Maintenance (Ongoing)
- Regular updates
- Performance monitoring
- Security patches
- Feature enhancements

## Risk Assessment

### High Risk Items
1. **GPU Compatibility**: Different GPU models may have issues
   - Mitigation: Test on target hardware

2. **Dependency Conflicts**: Version mismatches
   - Mitigation: Use virtual environments

3. **Performance Issues**: Container overhead
   - Mitigation: Optimize Docker configuration

### Medium Risk Items
1. **Network Configuration**: Firewall/port issues
   - Mitigation: Test connectivity early

2. **Storage Requirements**: Large model sizes
   - Mitigation: Monitor disk usage

3. **User Adoption**: Training requirements
   - Mitigation: Provide comprehensive documentation

### Low Risk Items
1. **Monitoring Setup**: Alert configuration
   - Mitigation: Test alerting system

2. **Backup Strategy**: Recovery testing
   - Mitigation: Regular backup tests

3. **Documentation**: Keeping up to date
   - Mitigation: Automate documentation generation

## Conclusion

This comprehensive implementation plan provides a complete roadmap for containerizing the ARCHER AI system, from initial setup to production deployment and ongoing maintenance. By following these detailed steps, you can achieve a robust, scalable, and maintainable containerized deployment of ARCHER with proper GPU acceleration, monitoring, and security.

The plan addresses all aspects of containerization including:
- Environment setup and dependency management
- Container build and testing procedures
- Performance optimization and benchmarking
- Production deployment strategies
- CI/CD integration for automated workflows
- Comprehensive monitoring and maintenance
- Troubleshooting and recovery procedures
- Security best practices

This implementation builds upon the successful initial containerization effort and provides the necessary details for a complete production-ready deployment.