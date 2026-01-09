#!/bin/bash

# ARCHER PyQt GUI Launcher - Host Version
# Runs the GUI on the host machine while connecting to Docker containers

echo "🚀 Starting ARCHER PyQt GUI (Host Mode)"
echo "🔗 Connecting to Docker backend services..."

# Set environment variables to connect to Docker services
export OLLAMA_HOST="http://localhost:11434"
export CHROMA_HOST="http://localhost:8001"
export BACKEND_HOST="http://localhost:8000"
export PYTHONPATH="$(pwd):$PYTHONPATH"

# Check if backend is reachable
echo "⏳ Checking backend connectivity..."
if curl -s "http://localhost:8000/health" > /dev/null; then
    echo "✅ Backend is healthy and ready"
else
    echo "❌ Backend not reachable. Starting containers..."
    docker compose up -d archer-backend archer-chroma archer-ollama
    sleep 10
fi

# Set X11 display
export DISPLAY=:0
export QT_X11_NO_MITSHM=1
export LIBGL_ALWAYS_INDIRECT=1

echo "🎨 Launching PyQt GUI..."
echo "📝 GUI will connect to:"
echo "   - Ollama: $OLLAMA_HOST"
echo "   - ChromaDB: $CHROMA_HOST"
echo "   - Backend: $BACKEND_HOST"

# Run the PyQt GUI
python3 src/ui/archer_gui.py

echo "👋 GUI application exited"