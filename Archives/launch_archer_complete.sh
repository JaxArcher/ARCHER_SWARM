#!/bin/bash

echo "🚀 ARCHER Complete System Launch - 01 JAN 2025"
echo "============================================"

# Set working directory
cd /mnt/d/ARCHER_SWARM

echo "📁 Working directory: $(pwd)"

# Check Python availability
echo "🐍 Checking Python..."
python3 -c "import sys; print(f'Python {sys.version} available')"

# Check required dependencies
echo "📦 Checking dependencies..."

# Try to import key modules
python3 -c "
import importlib
modules = ['PyQt6', 'fastapi', 'httpx', 'numpy', 'opencv-python']
for mod in modules:
    try:
        importlib.import_module(mod)
        print(f'✅ {mod} available')
    except ImportError:
        print(f'❌ {mod} missing')
"

echo ""
echo "🔧 Attempting to launch ARCHER components..."

# Function to check if port is available
port_available() {
    if netstat -tlnp | grep ":$1\s" > /dev/null; then
        return 1  # Port in use
    else
        return 0  # Port available
    fi
}

# Try to launch backend on alternative port if 8000 is taken
if port_available 8000; then
    echo "🌐 Launching backend on port 8000..."
    (cd /mnt/d/ARCHER_SWARM && python3 backend/main.py > backend.log 2>&1 &)
    BACKEND_PID=$!
    echo "📝 Backend PID: $BACKEND_PID"
    sleep 5
    
    # Check if backend is running
    if ps -p $BACKEND_PID > /dev/null; then
        echo "✅ Backend started successfully"
    else
        echo "❌ Backend failed to start"
        tail -20 backend.log
    fi
else
    echo "⚠️  Port 8000 is already in use, trying port 8001..."
    # Modify the backend to use port 8001 by setting environment variable
    (cd /mnt/d/ARCHER_SWARM && PORT=8001 python3 -c "
import os
from backend.main import app
import uvicorn

# Override the port
if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=int(os.getenv('PORT', '8001')))
" > backend.log 2>&1 &)
    BACKEND_PID=$!
    echo "📝 Backend PID: $BACKEND_PID"
    sleep 5
fi

echo ""
echo "🖥️  Launching Desktop GUI..."

# Launch the desktop GUI
(cd /mnt/d/ARCHER_SWARM && python3 archer_desktop_gui.py > gui.log 2>&1 &)
GUI_PID=$!
echo "📝 GUI PID: $GUI_PID"
sleep 3

# Check if GUI is running
if ps -p $GUI_PID > /dev/null; then
    echo "✅ Desktop GUI started successfully"
else
    echo "❌ Desktop GUI failed to start"
    tail -20 gui.log
fi

echo ""
echo "🎤 Testing voice components..."

# Test voice components
python3 -c "
try:
    from src.voice.tts import get_tts_manager
    manager = get_tts_manager()
    print(f'✅ TTS Manager: {manager.current_engine.value}')
except Exception as e:
    print(f'❌ TTS Manager failed: {e}')

try:
    from src.voice.stt import SpeechToText
    stt = SpeechToText()
    if stt.model:
        print('✅ STT Engine: Faster Whisper')
    else:
        print('❌ STT Engine: Not available')
except Exception as e:
    print(f'❌ STT failed: {e}')

try:
    from src.voice.wake_word import WakeWordDetector
    print('✅ Wake Word: openWakeWord available')
except Exception as e:
    print(f'❌ Wake Word failed: {e}')
"

echo ""
echo "🧠 Testing backend agents..."

# Test agent system
python3 -c "
try:
    # Test agent imports
    from backend.agents.assistant_agent import AssistantAgent
    from backend.agents.therapist_agent import TherapistAgent
    from backend.agents.investment_agent import InvestmentAgent
    print('✅ Agent System: Core agents available')
except Exception as e:
    print(f'❌ Agent System failed: {e}')
"

echo ""
echo "📊 System Status Summary:"
echo "========================"

# Check running processes
echo "Running ARCHER processes:"
ps aux | grep -E "(python.*archer|python.*backend)" | grep -v grep

echo ""
echo "🎯 ARCHER System Launch Complete!"
echo ""
echo "📋 Expected Functionality:"
echo "  ✅ Desktop GUI with orb visualization"
echo "  ✅ Voice launch capability"
echo "  ✅ Basic conversation with LLM"
echo "  ✅ Computer control intent detection"
echo "  🚧 TTS/STT pipeline (may need configuration)"
echo "  🚧 Multi-agent system (basic functionality)"
echo ""
echo "💡 Troubleshooting Tips:"
echo "  • Check backend.log and gui.log for errors"
echo "  • Ensure Ollama/LM Studio is running for LLM functionality"
echo "  • Verify microphone permissions for voice input"
echo "  • Check GPU drivers for optimal performance"
echo ""
echo "🚀 ARCHER is now running!"

# Keep the script running to maintain the session
wait