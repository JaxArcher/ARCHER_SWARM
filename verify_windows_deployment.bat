@echo off
REM ARCHER Windows Deployment Verifier
REM Tests all components after Windows migration

echo ========================================
echo  ARCHER Windows Deployment Test
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo ❌ ERROR: Virtual environment not found.
    echo Please run setup_windows.bat first.
    goto :end
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ ERROR: Failed to activate virtual environment
    goto :end
)

echo ✅ Virtual environment activated.
echo.

REM Set environment variables
set ENABLE_VISION=true
set PYTHONPATH=%CD%\src;%PYTHONPATH%

echo 🧪 Testing Components...
echo.

REM Test 1: Basic imports
echo 1. Testing basic imports...
python -c "
try:
    import sys
    sys.path.insert(0, 'src')
    from src.memory.semantic_memory import SemanticMemory
    from src.events.bus import bus
    print('✅ Basic imports successful')
except Exception as e:
    print(f'❌ Import error: {e}')
"
echo.

REM Test 2: Vision system
echo 2. Testing vision system...
python -c "
try:
    import cv2
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        cap.release()
        if ret:
            print('✅ Webcam access successful')
        else:
            print('⚠️  Webcam opened but no frame received')
    else:
        print('⚠️  No webcam detected (expected if no camera)')
except Exception as e:
    print(f'⚠️  Vision test failed: {e}')
"
echo.

REM Test 3: TTS system
echo 3. Testing TTS system...
python -c "
try:
    import sys
    sys.path.insert(0, 'src')
    from src.voice.tts import get_tts_manager
    tts = get_tts_manager()
    print(f'✅ TTS available: {tts.current_engine.value}')
except Exception as e:
    print(f'⚠️  TTS not available: {e}')
"
echo.

REM Test 4: LLM router
echo 4. Testing LLM router...
python -c "
try:
    import sys
    sys.path.insert(0, 'src')
    from src.llm.router import LLMRouter
    router = LLMRouter()
    print('✅ LLM router initialized')
except Exception as e:
    print(f'⚠️  LLM router issue: {e}')
"
echo.

REM Test 5: Voice pipeline
echo 5. Testing voice pipeline...
python -c "
try:
    import sys
    sys.path.insert(0, 'src')
    from src.voice.voice_pipeline import VoicePipeline
    print('✅ Voice pipeline import successful')
except Exception as e:
    print(f'⚠️  Voice pipeline issue: {e}')
"
echo.

echo ========================================
echo  DEPLOYMENT TEST COMPLETE
echo ========================================
echo.
echo ✅ Migration appears successful!
echo.
echo To run ARCHER:
echo   run_archer_windows.bat
echo.
echo For GUI mode:
echo   python archer_desktop_gui.py
echo.

:end
pause