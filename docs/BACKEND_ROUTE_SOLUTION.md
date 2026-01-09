# 🎯 Backend Route Solution

## Issue Identified

The backend is running and healthy, but it's returning 404 errors because:

1. **The backend has agent routes** (`/agent/invoke`, `/agent/log_passive`, etc.)
2. **The backend does NOT have LLM generation routes** (`/generate`, `/llm/generate`)
3. **The GUI is trying to use LLM routes that don't exist**

---

## 📋 Current Backend Routes

From `backend/main.py`, the backend has these routes:

```
GET     /                   # Root
GET     /health             # Health check
POST    /agent/invoke       # Invoke agent
POST    /agent/log_passive  # Log passive event
GET     /agent/reminders    # Get reminders
POST    /agent/reminders/{rid}/complete  # Complete reminder
POST    /agent/reminders    # Create reminder
GET     /agent/proactive    # Get proactive events
```

---

## 🚀 Solution Options

### Option 1: Add LLM Generation Route to Backend (Recommended)

Add the missing `/llm/generate` route to `backend/main.py`:

```python
# Add this to backend/main.py after the existing routes

@app.post("/llm/generate")
async def generate_llm_response(
    prompt: str = Body(..., embed=True),
    model: str = Body("llama3:latest", embed=True),
    session_id: str = Body("default", embed=True)
):
    """
    Generate LLM response via Ollama
    """
    try:
        # Call Ollama API
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "response": data.get("response", ""),
                    "status": "success",
                    "tokens": data.get("eval_count", 0)
                }
            else:
                return {
                    "error": f"Ollama error: {response.status_code}",
                    "status": "error"
                }
                
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }
```

**After adding this route:**
1. Restart the backend: `docker restart archer_backend`
2. The GUI will be able to use `/llm/generate` successfully

### Option 2: Modify GUI to Use Existing Routes

If you can't modify the backend, update the GUI to use the existing agent routes:

```python
# In the GUI code, change the LLM call to use agent/invoke
response = requests.post(
    'http://localhost:8000/agent/invoke',
    json={
        'agent_name': 'llm_agent',
        'task': 'generate_text',
        'input': user_input
    }
)
```

### Option 3: Create a Proxy Service

Create a simple proxy that maps `/llm/generate` to the appropriate agent route:

```python
# proxy.py
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.post('/llm/generate')
def proxy():
    data = request.json
    
    # Forward to agent/invoke
    response = requests.post(
        'http://localhost:8000/agent/invoke',
        json={
            'agent_name': 'llm_agent',
            'task': 'generate_text',
            'input': data.get('prompt', '')
        }
    )
    
    return jsonify(response.json())

if __name__ == '__main__':
    app.run(port=8001)
```

Then configure the GUI to use `http://localhost:8001/llm/generate`

---

## 📋 Recommendation

**Option 1 (Add LLM Route)** is the best solution because:
1. It's the cleanest approach
2. It matches what the GUI expects
3. It properly separates concerns (LLM vs Agent routes)
4. It's easy to implement

---

## 🎯 Implementation Steps for Option 1

1. **Edit `backend/main.py`**:
   ```bash
   # On Linux/Mac
   nano backend/main.py
   
   # On Windows
   notepad backend/main.py
   ```

2. **Add the LLM route** (copy the code from above)

3. **Restart the backend**:
   ```powershell
   docker restart archer_backend
   ```

4. **Test the new route**:
   ```powershell
   curl http://localhost:8000/llm/generate -d '{"prompt": "test", "model": "llama3:latest"}'
   ```

5. **Launch the GUI**:
   ```powershell
   python archer_desktop_gui.py
   ```

---

## 🎉 Expected Result

After implementing Option 1:
- ✅ GUI can successfully call `/llm/generate`
- ✅ Backend returns LLM responses
- ✅ No more 404 errors
- ✅ Full system functionality

---

**Let me know if you'd like me to provide the exact code changes or if you need help with any of these options!**