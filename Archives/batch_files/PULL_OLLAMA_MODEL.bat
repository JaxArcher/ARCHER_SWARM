@echo off
REM ARCHER Ollama Model Loader
REM Pulls a model into Ollama for LLM functionality

echo ========================================
echo  ARCHER Ollama Model Loader
 echo ========================================
echo.

REM Check if Ollama is running
curl http://localhost:11434/api/tags > nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Ollama server is not running!
    echo Please start Ollama first:
    echo   docker start ollama_server
    pause
    exit /b 1
)

echo ✅ Ollama server is running
echo.

REM Ask user which model to pull
set /p model="Enter model name (llama3, mistral, qwen, etc): "
if "%model%"=="" set model=llama3

echo Pulling model: %model%
echo This may take several minutes...
echo.

REM Pull the model
curl -X POST http://localhost:11434/api/pull -d "{\"name\": \"%model%\"}" -H "Content-Type: application/json"

if %errorlevel% equ 0 (
    echo.
    echo ✅ Model pull started successfully!
    echo.
    echo Checking available models...
    curl http://localhost:11434/api/tags
    echo.
    echo 🎉 Model loaded! You can now use LLM features.
    echo Try launching ARCHER:
    echo   python gui_main.py
) else (
    echo.
    echo ❌ Model pull failed. Check Ollama logs:
    echo   docker logs ollama_server
)

pause