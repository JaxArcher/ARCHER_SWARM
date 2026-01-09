# 🔧 Fix Backend Connection Issue

## Specific Instructions to Resolve Backend 404 Error

---

## 📋 Current Issue

**Symptom:** Backend returns `404 Not Found` when GUI tries to connect

**Root Cause:** The backend route configuration doesn't match what the GUI expects

---

## 🎯 Step-by-Step Fix

### 1. Identify the Correct Backend Route

The backend is running but the GUI is using the wrong route. Let's find the correct one:

```powershell
cd D:\ARCHER_SWARM

python -c "
import requests
import json

# Test all possible routes
routes = [
    '/api/llm/generate',    # Most likely
    '/api/generate',        # Alternative
    '/generate',            # Simple
    '/v1/generate'          # Versioned
]

print('Testing backend routes...')
print('=' * 50)

for route in routes:
    try:
        response = requests.post(
            f'http://localhost:8000{route}',
            json={'user_input': 'test', 'session_id': 'test', 'context': []},
            timeout=10
        )
        print(f'Route: {route}')
        print(f'Status: {response.status_code}')
        
        if response.status_code == 200:
            print(f'✅ WORKING ROUTE FOUND: {route}')
            print(f'Response: {response.json()}')
            
            # Save the working route
            with open('working_route.txt', 'w') as f:
                f.write(route)
            
            break
        elif response.status_code == 404:
            print(f'❌ Not found: {route}')
        else:
            print(f'⚠️  Error {response.status_code}: {route}')
            
    except Exception as e:
        print(f'❌ Connection error on {route}: {str(e)[:40]}...')

print('=' * 50)
print('Route testing complete')
"
```

**Expected Output:** One of the routes should return `200 OK`

### 2. Configure the Desktop GUI to Use the Correct Route

Once you've identified the working route, configure the desktop GUI:

```powershell
# Read the working route from the file
$workingRoute = Get-Content working_route.txt

# Update the GUI configuration
# The GUI might be using a hardcoded route, so we need to find where it's configured

# Search for route configuration in GUI files
Select-String -Path "archer_desktop_gui.py" -Pattern "generate"
```

### 3. Update the Backend Configuration

If the backend needs to expose the correct route, update the backend configuration:

```powershell
# Check the backend main.py to see what routes are defined
findstr "@app" backend/main.py

# If the route is missing, you may need to add it to the backend
# This would require modifying the backend code
```

### 4. Test the Complete Connection

```powershell
# Test the complete GUI-backend-LLM flow
python -c "
import requests
import json

# Use the working route
working_route = '/api/llm/generate'  # Replace with the route you found

# Test the full flow
response = requests.post(
    f'http://localhost:8000{working_route}',
    json={
        'user_input': 'Hello, test message',
        'session_id': 'test_session',
        'context': []
    },
    timeout=30
)

print(f'Status: {response.status_code}')

if response.status_code == 200:
    print('✅ Backend connection works!')
    print(f'Response: {response.json()}')
else:
    print(f'❌ Error: {response.status_code}')
    print(f'Response: {response.text}')
"
```

---

## 🔧 Alternative Solutions

### Solution A: Modify GUI Configuration

If the GUI has a configuration file or environment variables:

```powershell
# Set the backend route via environment variable
$env:ARCHER_BACKEND_ROUTE = '/api/llm/generate'  # Use the working route

# Launch the GUI
python archer_desktop_gui.py
```

### Solution B: Update Backend Routes

If you have access to modify the backend:

```python
# In backend/main.py, ensure this route exists:
@app.post("/api/llm/generate")
async def generate_llm_response(request: Request):
    data = await request.json()
    # Process the request and return response
    return {"response": "LLM response", "status": "success"}
```

### Solution C: Use Route Redirection

If you can't modify the backend, create a proxy:

```powershell
# Create a simple proxy script
python -c "
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.route('/api/llm/generate', methods=['POST'])
def proxy():
    # Forward to the working route
    response = requests.post(
        'http://localhost:8000/api/generate',  # The working route
        json=request.json,
        timeout=30
    )
    return jsonify(response.json())

if __name__ == '__main__':
    app.run(port=8001)
"

# Then configure GUI to use http://localhost:8001/api/llm/generate
```

---

## 📚 Backend Configuration Reference

### Common Backend Routes

```ini
# Health check
GET  /health

# LLM Generation (try these in order)
POST /api/llm/generate    # Preferred
POST /api/generate        # Alternative
POST /generate            # Simple
POST /v1/generate        # Versioned

# Model Management
GET  /models
POST /models/load

# Configuration
GET  /config
POST /config
```

### Backend Configuration File

If the backend uses a configuration file (e.g., `config.yaml`):

```yaml
# backend/config.yaml
routes:
  llm_generate: "/api/llm/generate"
  health: "/health"
  models: "/models"

ollama:
  base_url: "http://localhost:11434"
  default_model: "llama3:latest"
```

---

## 🎯 Final Verification

After applying the fix:

```powershell
# 1. Test the backend health
curl http://localhost:8000/health

# 2. Test the working route
curl http://localhost:8000$(type working_route.txt) -d '{"user_input": "test", "session_id": "test", "context": []}'

# 3. Launch the GUI
python archer_desktop_gui.py
```

---

## ✅ Success Criteria

The backend connection is fixed when:

- [ ] `curl http://localhost:8000/health` returns `{"status":"ok"}`
- [ ] One of the tested routes returns `200 OK`
- [ ] The GUI can successfully send requests to the backend
- [ ] LLM responses appear in the GUI
- [ ] No more 404 errors

---

## 📋 Additional Troubleshooting

### If No Routes Work

If none of the routes return 200 OK, try these additional steps:

```powershell
# 1. Check if backend is actually running
curl http://localhost:8000/health

# 2. Check backend logs for errors
docker logs archer_backend

# 3. Restart the backend container
docker restart archer_backend

# 4. Check if the backend needs to be rebuilt
docker-compose up -d archer-backend

# 5. Verify the backend is using the correct port
netstat -ano | findstr 8000

# 6. Check the backend configuration
findstr "@app" backend/main.py
```

### If Routes Work But GUI Still Fails

```powershell
# 1. Check GUI logs for errors
python archer_desktop_gui.py 2> gui_error.log

# 2. Verify GUI configuration
findstr "8000" archer_desktop_gui.py

# 3. Check network connectivity
Test-NetConnection -ComputerName localhost -Port 8000

# 4. Test with different session IDs
python -c "
import requests
response = requests.post(
    'http://localhost:8000/api/llm/generate',
    json={'user_input': 'test', 'session_id': 'new_session', 'context': []},
    timeout=30
)
print(response.status_code, response.text)
"
```

### If Ollama Connection Fails

```powershell
# 1. Test Ollama directly
curl http://localhost:11434/api/tags

# 2. Check Ollama logs
docker logs ollama_server

# 3. Restart Ollama
docker restart ollama_server

# 4. Verify model is loaded
curl http://localhost:11434/api/tags

# 5. Test generation with timeout
curl --max-time 60 http://localhost:11434/api/generate -d '{"model": "llama3:latest", "prompt": "test"}'
```

---

## 📋 Advanced Solutions

### Solution: Create a Custom Backend Route

If the backend doesn't have the expected route, you can create a simple proxy:

```powershell
# Create proxy.py
@"
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.route('/api/llm/generate', methods=['POST'])
def proxy_to_backend():
    try:
        # Forward to the actual working backend route
        response = requests.post(
            'http://localhost:8000/api/generate',  # Use the working route
            json=request.json,
            timeout=30
        )
        return jsonify(response.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001)
"@ | Out-File proxy.py

# Run the proxy
python proxy.py

# Configure GUI to use the proxy
# The GUI should now use http://localhost:8001/api/llm/generate
```

### Solution: Modify Backend Code

If you can modify the backend code, add the missing route:

```python
# In backend/main.py, add this route if missing
@app.post("/api/llm/generate")
async def generate_llm_response(request: Request):
    """
    Generate LLM response via Ollama
    """
    try:
        data = await request.json()
        user_input = data.get("user_input", "")
        session_id = data.get("session_id", "default")
        context = data.get("context", [])
        
        # Process the request (add your logic here)
        # For now, return a test response
        return {
            "response": f"Response to: {user_input}",
            "session_id": session_id,
            "context": context,
            "status": "success"
        }
        
    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }, 400
```

### Solution: Use Environment Variables

Configure the GUI to use environment variables for flexibility:

```powershell
# Set environment variables
$env:ARCHER_BACKEND_URL = "http://localhost:8000"
$env:ARCHER_BACKEND_ROUTE = "/api/generate"  # Use the working route

# Launch GUI with environment variables
python archer_desktop_gui.py
```

---

## 📋 Summary

**Issue:** Backend returns 404 when GUI tries to connect

**Solution:**
1. Test all possible backend routes to find the working one
2. Configure the GUI to use the correct route
3. Update backend configuration if needed
4. Verify the complete connection
5. Use advanced solutions if basic fixes don't work

**Result:** GUI successfully connects to backend and receives LLM responses

---

**Need more help?**
- Check backend logs: `docker logs archer_backend`
- Test routes manually: Use the route testing script
- Review backend code: Check `backend/main.py` for route definitions
- Try advanced solutions: Create proxy or modify backend code
- Consult this documentation: For comprehensive troubleshooting

**Support:** This document provides specific instructions for fixing the backend connection issue with additional troubleshooting steps for persistent problems.