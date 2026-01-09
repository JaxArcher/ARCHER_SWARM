#!/bin/bash
# Health Check Script for ARCHER Container
# Based on ARCHER Containerization Implementation Plan

set -e

echo "=== ARCHER Health Check ==="

# Check if the application is running
if pgrep -f "python.*src/main.py" > /dev/null; then
    echo "✅ ARCHER main process is running"
else
    echo "❌ ARCHER main process is not running"
    exit 1
fi

# Check if Xvfb is running (for GUI containers)
if pgrep -f "Xvfb" > /dev/null; then
    echo "✅ Xvfb is running"
else
    echo "⚠️  Xvfb is not running (may not be needed for headless mode)"
fi

# Check GPU status
if command -v nvidia-smi &> /dev/null; then
    echo "✅ GPU drivers available"
    GPU_STATUS=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits)
    echo "GPU Utilization: ${GPU_STATUS}%"
else
    echo "⚠️  GPU drivers not available (may be running in CPU mode)"
fi

# Check memory usage
MEM_USAGE=$(free -m | awk '/Mem:/ {printf "%.1f%%", $3/$2 * 100}')
echo "Memory Usage: ${MEM_USAGE}"

# Check disk space
DISK_USAGE=$(df -h / | awk '/\// {print $5}')
echo "Disk Usage: ${DISK_USAGE}"

# Check if backend API is responsive
if command -v curl &> /dev/null; then
    if curl -s http://localhost:8000/health > /dev/null; then
        echo "✅ Backend API is responsive"
    else
        echo "⚠️  Backend API not responding (may still be starting)"
    fi
fi

echo "=== Health Check Complete ==="
echo "✅ ARCHER container is healthy"