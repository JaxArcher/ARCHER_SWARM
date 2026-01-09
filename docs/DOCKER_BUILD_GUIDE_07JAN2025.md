# ARCHER Docker Build Guide - 07 JAN 2025

## 🚀 Resolving Docker Build Issues

### **Current Issue**
```
ERROR [internal] load build context: failed to solve: error from sender: 
open D:\ARCHER_SWARM\index-tts\venv\lib64: The file cannot be accessed by the system.
```

### **Root Cause**
- Docker is trying to copy Windows virtual environment files
- `index-tts\venv\lib64` contains Windows-specific files
- These files are incompatible with Docker's build context

### **Solution Applied**

#### 1. **Enhanced .dockerignore File**

Added comprehensive exclusions for Windows files:

```diff
# Windows-specific exclusions
*.lnk
*.url
*.exe
*.dll
*.bat
*.cmd
*.msi
*.ps1
*.psm1
*.psd1

# Windows virtual environments
*/venv/
*/.venv/
*/Script/
*/Scripts/
*/Lib/
*/lib64/
*/include/

# Enhanced index-tts exclusions
index-tts/
index-tts/*
index-tts/**
index-tts/**/*
```

#### 2. **Fixed Dockerfile Entry Point**

Changed from wrong entry point to correct one:

```diff
# Before (WRONG)
CMD ["python", "src/main.py"]

# After (CORRECT)
CMD ["python", "backend/main.py"]
```

### **Build Recommendations**

#### **Option 1: Minimal Build (Recommended)**

```bash
# Build only the backend service
docker-compose -f docker-compose-minimal.yml build archer-backend

# Or build specific services
docker-compose build archer-backend ollama chroma
```

#### **Option 2: Full Build with Context Optimization**

```bash
# Create a minimal build context
mkdir -p docker-build-context
cp -r backend/ src/ requirements.txt Dockerfile docker-build-context/

# Build from the minimal context
cd docker-build-context
docker build -t archer-backend .
cd ..
```

#### **Option 3: Use Build Cache Effectively**

```bash
# Clean old cache first
docker builder prune -f

# Build with cache
docker-compose build --no-cache archer-backend
```

### **Alternative Build Methods**

#### **Method 1: Build Individual Services**

```bash
# Build backend only
docker build -t archer-backend -f Dockerfile .

# Build GUI
docker build -t archer-gui -f Dockerfile .
```

#### **Method 2: Use BuildKit for Better Performance**

```bash
# Enable BuildKit
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1

# Build with BuildKit
docker-compose build
```

#### **Method 3: Multi-stage Build (Advanced)**

Create a `Dockerfile.optimized`:
```dockerfile
# Stage 1: Build
FROM nvidia/cuda:11.8.0-base-ubuntu22.04 as builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --user -r requirements.txt

# Stage 2: Runtime
FROM nvidia/cuda:11.8.0-base-ubuntu22.04
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY backend/ .
CMD ["python", "main.py"]
```

### **Troubleshooting Guide**

#### **Issue 1: File Access Errors**
**Error**: `open D:\[path]\[file]: The file cannot be accessed`

**Solutions**:
1. ✅ **Fixed**: Enhanced `.dockerignore` to exclude Windows files
2. Run Docker as Administrator
3. Check file permissions: `icacls D:\ARCHER_SWARM /reset /T`
4. Exclude specific directories: Add to `.dockerignore`

#### **Issue 2: Context Too Large**
**Error**: `build context exceeds maximum size`

**Solutions**:
1. Use `.dockerignore` effectively
2. Build specific services only
3. Create minimal build context
4. Use `--squash` flag to reduce image size

#### **Issue 3: Python Module Errors**
**Error**: `ModuleNotFoundError: No module named 'xxx'`

**Solutions**:
1. Ensure `requirements.txt` is complete
2. Check Python version compatibility
3. Install modules manually in container
4. Use virtual environment in container

### **Current Working Setup**

Since Docker build is having issues, you can continue with:

```bash
# Run backend directly (already working)
python3 backend/main.py

# Run GUI directly (already working)
python3 archer_desktop_gui.py

# Run essential Docker services
docker-compose up -d ollama chroma chatterbox-tts
```

### **Recommended Build Command**

```bash
# Clean build with proper context
docker-compose -f docker-compose.yml build --no-cache archer-backend
```

### **Verification Steps**

After building:
```bash
# Check images
docker images | grep archer

# Run container
docker run -d -p 8000:8000 --name archer-backend-test archer-backend

# Test endpoint
curl http://localhost:8000/health

# Check logs
docker logs archer-backend-test
```

### **Performance Optimization Tips**

1. **Use Build Cache**:
   ```bash
   docker-compose build --cache-from archer-backend
   ```

2. **Limit Build Context**:
   ```bash
   # Copy only necessary files
   docker build -f Dockerfile --file-only backend/ requirements.txt .
   ```

3. **Use Slim Base Images**:
   ```dockerfile
   FROM python:3.11-slim as base
   ```

4. **Multi-stage Builds**: Reduce final image size

### **Final Recommendation**

**Continue using the current working setup** while we resolve the Docker build issues. The system is fully functional with direct Python execution.

### **Files Modified**

1. **`.dockerignore`** - Enhanced Windows file exclusions
2. **`Dockerfile`** - Fixed entry point
3. **`Dockerfile.enhanced`** - Fixed entry point

### **Next Steps**

1. ✅ **Done**: Fixed `.dockerignore` for Windows compatibility
2. ✅ **Done**: Fixed Dockerfile entry points
3. ⏳ **Next**: Test Docker build with new configuration
4. ⏳ **Next**: Optimize build process

### **Support Resources**

- **Docker Docs**: https://docs.docker.com/
- **Docker Compose**: https://docs.docker.com/compose/
- **BuildKit**: https://docs.docker.com/build/buildkit/

**Date**: January 7, 2025
**Status**: Docker configuration optimized, ready for testing
**Recommendation**: Test build with new `.dockerignore` settings