# Debugging 500 Internal Server Errors

If you encounter a 500 error on the `/agent/invoke` endpoint:

## 🔍 Step-by-Step Debugging

### 1. Check Backend Logs First
```powershell
Get-Content -Path "backend.log" -Tail 100
```

Look for:
- Stack traces
- Error messages
- Validation errors
- Database connection issues

### 2. Test with Minimal Request
```powershell
$body = @{
    messages = @(
        @{
            role = "user"
            content = "Hello"
        }
    )
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/agent/invoke" -Method Post `
  -ContentType "application/json" `
  -Body $body
```

### 3. Verify Backend Code

Check the backend's `InvokeRequest` model in `backend/main.py`:

```python
from pydantic import BaseModel
from typing import List

class ChatMessage(BaseModel):
    role: str
    content: str

class InvokeRequest(BaseModel):
    messages: List[ChatMessage]
```

### 4. Add Backend Logging

Add detailed logging to the agent/invoke endpoint:

```python
@app.post("/agent/invoke")
async def agent_invoke(req: InvokeRequest):
    try:
        logger.info(f"Agent invoke request: {req.json()}")
        # Your existing code
    except Exception as e:
        logger.error(f"Agent invoke error: {str(e)}")
        logger.error(f"Request: {req.json()}")
        raise
```

### 5. Common Fixes

#### Missing Fields
Ensure all required fields are present in the request:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "Hello"
    }
  ]
}
```

#### Validation Errors
Check Pydantic model validation in backend/main.py

#### Database Issues
Verify database connections are working

#### Dependency Issues
Check all imports are working:
```powershell
pip install -r requirements.txt
```

### 6. Restart Backend

Sometimes a simple restart helps:

```powershell
# Find and kill backend process
$backendPid = (Get-Process python).Id
if ($backendPid) { taskkill /PID $backendPid /F }

# Restart
python backend/main.py
```

## 🎯 Expected Outcomes

After applying these fixes:
- ✅ 500 errors resolved
- ✅ Agent invoke endpoint working
- ✅ Full end-to-end functionality
- ✅ Proper error logging

## 📚 Additional Resources

- Check `backend/main.py` for endpoint definitions
- Verify `src/voice/tts.py` for TTS integration
- Review `src/llm/router.py` for LLM routing
- Test with Postman for API debugging

## 🔧 Fix for KeyError in TTS Callback

If you see `KeyError: slice(None, 100, None)`:

### Issue
The TTS callback assumes `gpu_response` is a string but receives a different format.

### Fix
In `backend/main.py`, update the `speak_response` function:

```python
async def speak_response(text: str):
    """Send text to TTS service"""
    try:
        # Handle different response formats
        text_to_speak = text if isinstance(text, str) else str(text)
        logger.info(f"TTS would speak: {text_to_speak[:100] if text_to_speak else 'No text'}")
        # Rest of the function
    except Exception as e:
        logger.error(f"TTS speak error: {e}")
```

In `src/llm/parallel_verifier.py`:

```python
# Ensure proper response format
gpu_text = gpu_response if isinstance(gpu_response, str) else str(gpu_response)
await on_gpu_ready(gpu_text)
```

### Restart Required
After making these changes, restart the backend:

```powershell
# Kill backend process
$backendPid = (Get-Process python).Id
if ($backendPid) { taskkill /PID $backendPid /F }

# Restart
python backend/main.py
```

**Use this guide to debug and fix the 500 Internal Server Error and KeyError!** 🎉