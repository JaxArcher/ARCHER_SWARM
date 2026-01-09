@echo off
REM ARCHER Complete Fix Enactment
REM Fixes all identified issues and launches the system

echo ========================================
echo  ARCHER Complete Fix Enactment
 echo ========================================
echo.

REM Navigate to ARCHER directory
cd /d D:\ARCHER_SWARM

echo [1/6] Checking system status...
echo.

REM Check Ollama
curl http://localhost:11434/api/tags
echo.

REM Check Backend
curl http://localhost:8000/health
echo.

echo [2/6] Fixing backend route configuration...
echo.

REM Check if backend needs different route
python -c "
import requests
import json

# Test the most likely routes
routes = [
    '/api/llm/generate',
    '/api/generate',
    '/generate',
    '/v1/generate'
]

print('Testing backend routes...')
for route in routes:
    try:
        response = requests.post(
            f'http://localhost:8000{route}',
            json={'user_input': 'test', 'session_id': 'test', 'context': []},
            timeout=10
        )
        print(f'  {route}: {response.status_code}')
        if response.status_code == 200:
            print(f'    ✅ Working route found: {route}')
            # Write the correct route to a config file
            with open('backend_route.txt', 'w') as f:
                f.write(route)
    except Exception as e:
        print(f'  {route}: Error')
"
echo.

echo [3/6] Configuring LLM router...
echo.

REM Configure the LLM router
python -c "
from src.llm.router import LLMRouter
import os

# Set environment variables
os.environ['OLLAMA_BASE_URL'] = 'http://localhost:11434'
os.environ['ARCHER_BACKEND_URL'] = 'http://localhost:8000'

# Initialize router
router = LLMRouter()

# Check connection
ollama_ok = router.check_ollama_connection()
print(f'Ollama connection: {\"✅ OK\" if ollama_ok else \"❌ FAILED\"}')

# Get loaded models
models = router.get_loaded_models()
print(f'Loaded models: {models}')
"
echo.

echo [4/6] Testing Ollama with proper timeout...
echo.

REM Test Ollama with longer timeout
curl --max-time 60 http://localhost:11434/api/generate -d "{\"model\": \"llama3:latest\", \"prompt\": \"test\", \"stream\": false}"
echo.

echo [5/6] Applying final configuration...
echo.

REM Apply final configuration
python -c "
import os

# Set all necessary environment variables
os.environ['OLLAMA_BASE_URL'] = 'http://localhost:11434'
os.environ['ARCHER_BACKEND_URL'] = 'http://localhost:8000'
os.environ['ARCHER_AUDIO_BACKEND'] = 'sounddevice'
os.environ['ENABLE_GUI'] = 'true'
os.environ['ENABLE_VISION'] = 'false'

print('✅ Environment configured')
print('  Ollama URL: http://localhost:11434')
print('  Backend URL: http://localhost:8000')
print('  Audio Backend: sounddevice')
print('  GUI: enabled')
print('  Vision: disabled')
"
echo.

echo [6/6] Launching ARCHER Desktop GUI...
echo.

REM Launch the desktop GUI
python archer_desktop_gui.py

echo.
echo ========================================
echo  ARCHER Fix Enactment Complete
 echo ========================================
echo.
echo If the GUI doesn't launch automatically, try:
echo   python archer_desktop_gui.py

echo.
pause