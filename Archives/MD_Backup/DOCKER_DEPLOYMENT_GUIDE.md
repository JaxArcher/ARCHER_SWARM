# ARCHER TTS Deployment Guide

## Quick Deployment Options

### Option 1: Minimal Deployment (Fastest)
```bash
# Start only core services (no TTS)
docker-compose --profile minimal up -d
```

### Option 2: CPU-Only TTS
```bash
# Start core + Coqui TTS (CPU only, ~5-10 min build)
docker-compose --profile cpu-only up -d
```

### Option 3: Full TTS Stack (Slowest)
```bash
# Start everything including GPU TTS engines
docker-compose --profile full-tts up -d
```

## Pre-built Images (Recommended)

If you have access to a powerful machine, pre-build and push images:

```bash
# Build optimized Coqui TTS image
docker build -f Dockerfile.coqui.optimized -t your-registry/archer-coqui-tts:latest .
docker push your-registry/archer-coqui-tts:latest

# Then update docker-compose.yml to use pre-built images instead of build contexts
```

## Cloud Deployment Options

### AWS/GCP/Azure
- Use larger instance types (c5.4xlarge or equivalent)
- Enable GPU instances for IndexTTS/Bark
- Use Docker layer caching with buildx

### Local Development
- Use Docker Desktop with increased resources
- Pre-pull base images: `docker pull python:3.10-slim`
- Use `--no-cache=false` for faster rebuilds

## Performance Optimizations

1. **Use buildx for layer caching**:
   ```bash
   docker buildx build --cache-to type=local,dest=/tmp/.buildx-cache --cache-from type=local,src=/tmp/.buildx-cache -f Dockerfile.coqui .
   ```

2. **Parallel builds**:
   ```bash
   docker-compose build --parallel
   ```

3. **Use faster storage** (SSD recommended)

## Monitoring Build Progress

```bash
# Monitor build logs
docker-compose build --progress=plain coqui-tts

# Check container status
docker-compose ps

# View logs
docker-compose logs -f coqui-tts
```

## Troubleshooting

- **Build hangs**: Increase Docker memory limits (8GB+ recommended)
- **CUDA issues**: Ensure NVIDIA drivers are installed on host
- **Port conflicts**: Check if ports 5002, 5003, 7861 are available
- **Disk space**: Ensure 20GB+ free space for builds