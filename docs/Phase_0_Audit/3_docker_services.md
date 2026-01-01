# Docker Services Audit

## Configured Services (from docker-compose.yml)

### Service: archer-core
- **Image/Build**: Custom build (docker/core/Dockerfile)
- **Ports**: 8000 (main), 5001 (health check)
- **Status**: ✅ RUNNING (healthy)
- **Health**: ✅ HEALTHY
- **Purpose**: Main ARCHER application backend
- **GPU**: ✅ NVIDIA GPU enabled
- **Dependencies**: indextts, lm-studio services

### Service: indextts
- **Image/Build**: Custom build (docker/indextts/Dockerfile)
- **Ports**: 7861
- **Status**: ❌ NOT RUNNING
- **Health**: ❌ NOT DEFINED
- **Purpose**: IndexTTS service (State-of-the-Art TTS)
- **GPU**: ✅ NVIDIA GPU enabled
- **Issues**: Service not running

### Service: lm-studio
- **Image/Build**: ghcr.io/lmstudio-ai/lmstudio:latest
- **Ports**: 1234
- **Status**: ❌ NOT RUNNING
- **Health**: ❌ NOT DEFINED
- **Purpose**: LM Studio with Qwen LLM
- **GPU**: ✅ NVIDIA GPU enabled
- **Model**: qwen2.5-7b-instruct
- **Issues**: Service not running

### Service: redis
- **Image/Build**: redis:7-alpine
- **Ports**: 6379
- **Status**: ❌ NOT RUNNING
- **Health**: ❌ NOT DEFINED
- **Purpose**: Redis for session caching
- **Volumes**: redis-data
- **Issues**: Service not running

## Expected vs Actual

### Expected Services
- Ollama (port 11434) - GPU models
- ChromaDB (port 8001) - Vector storage
- Chatterbox TTS (port 5002) - Voice output
- F5-TTS (port 7860) - Alternative TTS
- Redis (port 6379) - Caching
- Backend API (port 8000) - Main API

### Actually Running
- ✅ **archer_backend**: Running (port 8000)
- ✅ **archer_chromadb**: Running (port 8001)
- ✅ **ollama_server**: Running (port 11434)
- ❌ **indextts**: Not running
- ❌ **lm-studio**: Not running
- ❌ **redis**: Not running

### Missing from docker-compose.yml
- **ollama_server**: Running but not defined in compose
- **archer_backend**: Running but named differently (archer-core in compose)
- **archer_chromadb**: Running but named differently (chromadb in compose)

## Service Health Checks

### Backend API
- **URL**: http://localhost:8000
- **Status**: ✅ REACHABLE
- **Health Endpoint**: http://localhost:8000/health
- **Response**: `{"status":"ok"}`
- **Endpoints**:
  - GET /health - Health check
  - POST /agent/invoke - Agent invocation
  - GET /agent/reminders - Reminder listing
  - POST /agent/reminders/{id}/complete - Reminder completion

### ChromaDB
- **URL**: http://localhost:8001
- **Status**: ✅ REACHABLE
- **Health Endpoint**: http://localhost:8001/api/v1/heartbeat
- **Response**: `{"error":"Unimplemented","message":"The v1 API is deprecated. Please use /v2 apis"}`
- **Status**: ✅ OPERATIONAL (v1 deprecated but service running)
- **v2 API**: Needs testing

### Ollama
- **URL**: http://localhost:11434
- **Status**: ❌ UNREACHABLE
- **Expected**: Local LLM serving
- **Issues**: Service running but API not reachable
- **Possible Causes**: Network configuration, port mapping

### IndexTTS
- **URL**: http://localhost:7861
- **Status**: ❌ NOT RUNNING
- **Expected**: State-of-the-art TTS service
- **Issues**: Service not started

### LM Studio
- **URL**: http://localhost:1234
- **Status**: ❌ NOT RUNNING
- **Expected**: Qwen LLM serving
- **Issues**: Service not started

### Redis
- **URL**: redis://localhost:6379
- **Status**: ❌ NOT RUNNING
- **Expected**: Session caching
- **Issues**: Service not started

## Critical Issues

### Blocking 🚨
1. **Docker Compose Mismatch**: Running services don't match compose definition
2. **Service Naming Inconsistency**: archer_backend vs archer-core
3. **Ollama Unreachable**: Running but API not accessible
4. **Missing Core Services**: IndexTTS, LM Studio, Redis not running

### High Priority ⚠️
1. **Standardize Service Names**: Align running services with compose
2. **Fix Ollama Connectivity**: Resolve API accessibility
3. **Start Missing Services**: IndexTTS, LM Studio, Redis
4. **Update Compose File**: Reflect actual running services

### Recommendations 💡
1. **Service Alignment**: `docker-compose up -d` to start all defined services
2. **Ollama Debugging**: Check container logs and network configuration
3. **Health Monitoring**: Implement comprehensive health checks
4. **Documentation**: Update README with actual service status

## Docker Service Analysis

### Service Discovery
```bash
# Check running containers
docker ps

# Check all containers (including stopped)
docker ps -a

# Check service logs
docker logs archer_backend

# Test service connectivity
curl http://localhost:8000/health
```

### Service Status Summary
```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Services Status                   │
├─────────────────┬─────────────────┬─────────────────────────┤
│ Service         │ Expected        │ Actual                  │
├─────────────────┼─────────────────┼─────────────────────────┤
│ archer-core     │ Running         │ ❌ Not running          │
│ indextts        │ Running         │ ❌ Not running          │
│ lm-studio       │ Running         │ ❌ Not running          │
│ redis           │ Running         │ ❌ Not running          │
│ archer_backend  │ Not defined     │ ✅ Running (healthy)    │
│ archer_chromadb│ Not defined     │ ✅ Running (healthy)    │
│ ollama_server   │ Not defined     │ ✅ Running (unreachable)│
└─────────────────┴─────────────────┴─────────────────────────┘
```

## Executive Summary

### What Works ✅
1. **Backend API**: Fully operational with health endpoint
2. **ChromaDB**: Running and responsive
3. **Ollama Container**: Running (connectivity issue)
4. **Core Services**: Backend functionality operational

### What's Broken ❌
1. **Service Mismatch**: Running services ≠ compose definition
2. **Ollama API**: Container running but API unreachable
3. **Missing Services**: IndexTTS, LM Studio, Redis not running
4. **Naming Inconsistency**: Service naming confusion

### What's Missing ⚠️
1. **Defined Services**: IndexTTS, LM Studio, Redis not started
2. **Service Alignment**: Compose file needs update
3. **Health Monitoring**: Comprehensive service monitoring
4. **Documentation**: Accurate service status documentation

### Overall Status
**Docker Services are 50% operational** - Core backend working, but missing critical components for full functionality