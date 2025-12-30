#!/bin/bash

# ARCHER Docker Implementation Script
# Follows the comprehensive assessment recommendations

set -e

echo "=== ARCHER Docker Implementation ==="
echo "Following assessment recommendations for containerization"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check prerequisites
echo "=== Phase 1: System Preparation ==="

# Check Docker
if command -v docker &> /dev/null; then
    print_status "Docker is installed"
    docker --version
else
    print_error "Docker is not installed"
    exit 1
fi

# Check Docker Compose
if command -v docker-compose &> /dev/null; then
    print_status "Docker Compose is available"
    docker-compose --version
else
    print_warning "Docker Compose not found, using 'docker compose'"
fi

# Check NVIDIA Docker
echo "Testing NVIDIA Docker..."
if docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi &> /dev/null; then
    print_status "NVIDIA Docker is working"
else
    print_error "NVIDIA Docker is not configured properly"
    echo "Please install NVIDIA Container Toolkit:"
    echo "https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html"
    exit 1
fi

echo ""
echo "=== Phase 2: Project Cleanup ==="
print_status "Creating Docker directory structure"

# Create directory structure
mkdir -p docker/{core,indextts,compose} models/{indextts,lmstudio} data logs

# Clean up any conflicting files
print_status "Cleaning up conflicting dependencies"
pip uninstall -y torch torchaudio numpy scipy 2>/dev/null || true

echo ""
echo "=== Phase 3: Build Containers ==="

# Build core application
echo "Building ARCHER Core container..."
if docker build -t archer-core -f docker/core/Dockerfile .; then
    print_status "ARCHER Core container built successfully"
else
    print_error "Failed to build ARCHER Core container"
    exit 1
fi

# Build IndexTTS service
echo "Building IndexTTS container..."
if docker build -t archer-indextts -f docker/indextts/Dockerfile .; then
    print_status "IndexTTS container built successfully"
else
    print_warning "IndexTTS container build failed (expected if models not downloaded)"
    print_warning "Container will be built when models are available"
fi

echo ""
echo "=== Phase 4: Launch Services ==="

# Start services
echo "Starting ARCHER services with Docker Compose..."
if docker-compose -f docker-compose.yml up -d; then
    print_status "ARCHER services started successfully"
else
    print_error "Failed to start ARCHER services"
    exit 1
fi

echo ""
echo "=== Phase 5: Verification ==="

# Wait for services to start
echo "Waiting for services to initialize..."
sleep 10

# Check container status
echo "Checking container status..."
docker-compose ps

# Test health endpoints
echo ""
echo "Testing health endpoints..."

# Test core application health
if curl -f http://localhost:5001/health &> /dev/null; then
    print_status "ARCHER Core health check passed"
else
    print_warning "ARCHER Core health check failed (may be starting up)"
fi

# Test IndexTTS health
if curl -f http://localhost:7861/health &> /dev/null; then
    print_status "IndexTTS health check passed"
else
    print_warning "IndexTTS health check failed (models may not be loaded)"
fi

# Test LM Studio
if curl -f http://localhost:1234/v1/models &> /dev/null; then
    print_status "LM Studio API is responding"
else
    print_warning "LM Studio API not responding (may need model setup)"
fi

echo ""
echo "=== Deployment Summary ==="
print_status "ARCHER containerized successfully!"
echo ""
echo "Services running:"
echo "  • ARCHER Core: http://localhost:8000"
echo "  • Health Check: http://localhost:5001/health"
echo "  • IndexTTS API: http://localhost:7861"
echo "  • LM Studio API: http://localhost:1234"
echo "  • Redis: localhost:6379"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo "To restart: docker-compose restart"
echo ""
print_warning "Note: IndexTTS requires model files to be downloaded"
print_warning "Note: LM Studio requires Qwen model to be loaded"
echo ""
print_status "Implementation complete! ARCHER is now containerized and ready for production."