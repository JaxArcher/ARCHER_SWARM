#!/bin/bash
# Xvfb Entrypoint Script for ARCHER GUI Container
# Based on ARCHER Containerization Implementation Plan

set -e

# Start Xvfb for headless GUI support
XVFB_WHD="${XVFB_WHD:-1920x1080x24}"
XVFB_SCREEN="${XVFB_SCREEN:-0}"

# Start Xvfb in the background
export DISPLAY=:${XVFB_SCREEN}
Xvfb :${XVFB_SCREEN} -screen ${XVFB_SCREEN} ${XVFB_WHD} +extension GLX +render -noreset &
XVFB_PID=$!

echo "Xvfb started on display :${XVFB_SCREEN} with PID ${XVFB_PID}"

# Wait for Xvfb to be ready
sleep 1

# Run GPU validation (as recommended in the plan)
echo "Running GPU validation..."
if [ -f /gpu-validation.sh ]; then
    /gpu-validation.sh
fi

# Execute the main command
echo "Starting ARCHER..."
exec "$@"

# Cleanup (though we should never get here)
kill ${XVFB_PID} 2>/dev/null || true