# ARCHER LLM Integration - Developer Instructions

## Developer Role: DEV09 - LLM Integration Specialist

**Date:** January 2026  
**Priority:** High  
**Estimated Effort:** 2-4 hours

---

## FILE LOCATIONS

| File | Location | Description |
|------|----------|-------------|
| **Project main.py** | `D:\AI\ARCHER_COMPLETE\main.py` | THE ACTUAL FILE TO MODIFY |
| **Reference Implementation** | Attached as `main_reference.py` | EXAMPLE CODE - Do not deploy directly, use as reference |
| **These Instructions** | This document | Read fully before starting |

**IMPORTANT:** The reference implementation (`main_reference.py`) is provided as a working example. Do NOT simply replace the project file with it. Instead:
1. Audit the actual project `main.py` first
2. Understand what exists and what integrations are in place
3. Use the reference as guidance for the LLM client pattern
4. Integrate the changes carefully, preserving any existing functionality

---

## 1. OBJECTIVE

Connect ARCHER's FastAPI backend to the local LLM infrastructure so that user messages receive actual AI responses instead of placeholder echo responses.

**Current State:** The `/agent/invoke` endpoint in `main.py` returns a stub response: `"You said: {user_message}"`

**Target State:** The endpoint calls Ollama (GPU) for conversation responses, with LM Studio (CPU) as fallback.

---

## 2. ARCHITECTURE CONTEXT

### LLM Configuration (CRITICAL - DO NOT CHANGE THIS DESIGN)

| Component | Server | Port | Device | Purpose |
|-----------|--------|------|--------|---------|
| **Ollama** | Docker or Native | 11434 | **GPU (RTX 5080)** | Active conversation, main LLM |
| **LM Studio** | Native Windows | 1234 | **CPU only** | Passive observer, fallback |

**Why this design:**
- Ollama gets full 16GB GPU VRAM for fast conversation responses
- LM Studio runs on CPU (GPU offload = 0) for background tasks
- No VRAM competition between services
- Observer never blocks conversation

### Current File Structure
```
D:\AI\ARCHER_COMPLETE\
├── main.py                 # FastAPI backend (MODIFY THIS)
├── graph.py                # PC control logic with basic Ollama for URL resolution
├── master_graph.py         # Full LangGraph MCP (has broken imports, DO NOT USE YET)
├── schemas.py              # Pydantic models (USE THESE)
├── models.py               # Legacy models (REFERENCE ONLY)
├── gui_main.py             # GUI wrapper
├── main_window.py          # PyQt6 main window (calls /agent/invoke)
├── state_manager.py        # System state management
├── memory_integration.py   # Mem0 integration
├── docker-compose.yml      # Container definitions
├── _env                    # Environment template
└── requirements*.txt       # Dependencies
```

---

## 3. IMPLEMENTATION TASKS

### Task 3.1: Audit Current main.py

**File:** `main.py`

**Check:**
1. Current `/agent/invoke` endpoint implementation
2. What models/schemas are imported
3. Any existing LLM connection attempts
4. mem0 integration status
5. Other endpoints that might be affected

**Expected Finding:** Stub response at line ~107:
```python
reply = f"OK — {last}" if last.strip().lower().startswith("say ") else f"You said: {last}"
```

### Task 3.2: Audit Dependencies

**Files:** `requirements.txt`, `requirements-core.txt`, `requirements-gpu.txt`

**Check:**
1. Is `httpx` installed? (needed for async HTTP to Ollama)
2. Is `openai` package available? (needed for LM Studio OpenAI-compatible API)
3. Current FastAPI/uvicorn versions

**Add if missing:**
```
httpx>=0.25.0
```

### Task 3.3: Audit Environment Configuration

**Files:** `_env`, `docker-compose.yml`

**Check:**
1. `OLLAMA_URL` or `OLLAMA_HOST` variable
2. `OLLAMA_MODEL` variable
3. `LMSTUDIO_URL` variable
4. `LMSTUDIO_MODEL` variable
5. Docker network configuration (can container reach host ports?)

**Expected Environment Variables:**
```bash
# Ollama (GPU) - Primary
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3:8b

# LM Studio (CPU) - Fallback
LMSTUDIO_URL=http://localhost:1234/v1
LMSTUDIO_MODEL=llama-3.2-1b-instruct
```

**Docker Note:** If backend runs in Docker, use `host.docker.internal` instead of `localhost`:
```bash
OLLAMA_URL=http://host.docker.internal:11434
LMSTUDIO_URL=http://host.docker.internal:1234/v1
```

### Task 3.4: Audit Downstream Consumers

**Files:** `main_window.py`, `gui_main.py`

**Check:**
1. How does `BackendWorker` call `/agent/invoke`?
2. What response format does it expect?
3. Does it handle `control_plan` in the response?
4. Any timeout configurations?

**Expected:** `main_window.py` lines 73-89 show `BackendWorker` expects:
```python
{
    "final_response": str,
    "control_plan": Optional[dict]
}
```

### Task 3.5: Audit graph.py for Conflicts

**File:** `graph.py`

**Check:**
1. Does it have its own LLM connection logic?
2. Is `_resolve_site_with_llm()` function using Ollama?
3. Any shared state that could conflict?

**Expected:** `graph.py` has `_resolve_site_with_llm()` that calls Ollama for URL resolution. This is separate from conversation and should continue to work.

### Task 3.6: Check master_graph.py Status

**File:** `master_graph.py`

**Check:**
1. What imports are broken?
2. Is this file currently used anywhere?
3. Should it be integrated or kept separate?

**Expected Finding:** Broken imports at top:
```python
from core.models.schemas import (...)  # Path doesn't exist
from core.mcp.quality_gate import (...)  # Path doesn't exist
from core.tools import get_all_tools  # Path doesn't exist
```

**Decision:** DO NOT integrate master_graph.py yet. Focus on getting basic LLM working first.

---

## 4. IMPLEMENTATION SPECIFICATION

### 4.1 Create LLM Client Class

Add to `main.py` (or create separate `llm_client.py`):

```python
import httpx
import os
import logging

logger = logging.getLogger(__name__)

# Configuration
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:8b")
LMSTUDIO_URL = os.getenv("LMSTUDIO_URL", "http://localhost:1234/v1")
LMSTUDIO_MODEL = os.getenv("LMSTUDIO_MODEL", "llama-3.2-1b-instruct")

class LLMClient:
    """Unified LLM client - Ollama (GPU) primary, LM Studio (CPU) fallback"""
    
    def __init__(self):
        self.http_client = httpx.AsyncClient(timeout=180.0)
        self.system_prompt = """You are ARCHER, an advanced AI personal assistant.
You are helpful, friendly, and concise. You assist with conversation, PC control,
reminders, and emotional support when needed."""

    async def chat_ollama(self, messages: list[dict]) -> str:
        """Call Ollama API (GPU)"""
        payload = {
            "model": OLLAMA_MODEL,
            "messages": [{"role": "system", "content": self.system_prompt}] + messages,
            "stream": False,
            "options": {"temperature": 0.7, "num_predict": 512}
        }
        
        response = await self.http_client.post(
            f"{OLLAMA_URL}/api/chat",
            json=payload
        )
        response.raise_for_status()
        return response.json().get("message", {}).get("content", "")

    async def chat_lmstudio(self, messages: list[dict]) -> str:
        """Call LM Studio API (CPU) - OpenAI compatible"""
        payload = {
            "model": LMSTUDIO_MODEL,
            "messages": [{"role": "system", "content": self.system_prompt}] + messages,
            "temperature": 0.7,
            "max_tokens": 512
        }
        
        response = await self.http_client.post(
            f"{LMSTUDIO_URL}/chat/completions",
            json=payload,
            headers={"Authorization": "Bearer lm-studio"}
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    async def chat(self, messages: list[dict]) -> str:
        """Get response - tries Ollama first, falls back to LM Studio"""
        try:
            logger.info(f"Calling Ollama ({OLLAMA_MODEL})...")
            return await self.chat_ollama(messages)
        except Exception as e:
            logger.warning(f"Ollama failed: {e}, trying LM Studio...")
        
        try:
            logger.info(f"Calling LM Studio ({LMSTUDIO_MODEL})...")
            return await self.chat_lmstudio(messages)
        except Exception as e:
            logger.error(f"Both LLM backends failed: {e}")
            return "I'm having trouble connecting to my language models. Please check that Ollama or LM Studio is running."

    async def close(self):
        await self.http_client.aclose()
```

### 4.2 Modify /agent/invoke Endpoint

Replace the stub response logic:

```python
# Create singleton
llm_client = LLMClient()

@app.on_event("shutdown")
async def shutdown():
    await llm_client.close()

@app.post("/agent/invoke", response_model=InvokeResponse)
async def agent_invoke(req: InvokeRequest):
    if not req.messages:
        raise HTTPException(status_code=422, detail="messages cannot be empty")

    # Get last user message for intent detection
    user_msgs = [m.content for m in req.messages if m.role == "user"]
    last_user_msg = user_msgs[-1] if user_msgs else ""
    
    # Detect PC control intent (keep existing logic from graph.py if applicable)
    plan = detect_pc_control_intent(last_user_msg)  # Implement or import
    
    # Convert to dict format for LLM
    messages_dict = [{"role": m.role, "content": m.content} for m in req.messages]
    
    # Get LLM response
    reply = await llm_client.chat(messages_dict)
    
    # mem0 integration (best-effort)
    if MEM is not None:
        try:
            MEM.add(text=last_user_msg)
        except Exception:
            pass

    return InvokeResponse(final_response=reply, control_plan=plan)
```

### 4.3 Add Health Check Endpoint

```python
@app.get("/health")
async def health():
    """Health check with LLM status"""
    ollama_ok = False
    lmstudio_ok = False
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{OLLAMA_URL}/api/tags")
            ollama_ok = r.status_code == 200
    except:
        pass
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{LMSTUDIO_URL}/models")
            lmstudio_ok = r.status_code == 200
    except:
        pass
    
    return {
        "status": "healthy" if (ollama_ok or lmstudio_ok) else "degraded",
        "ollama": {"url": OLLAMA_URL, "available": ollama_ok},
        "lmstudio": {"url": LMSTUDIO_URL, "available": lmstudio_ok}
    }
```

---

## 5. TESTING CHECKLIST

### 5.1 Unit Tests

```python
# test_llm_integration.py
import pytest
from httpx import AsyncClient
from main import app

@pytest.mark.asyncio
async def test_invoke_returns_response():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/agent/invoke", json={
            "messages": [{"role": "user", "content": "Hello, how are you?"}]
        })
        assert response.status_code == 200
        data = response.json()
        assert "final_response" in data
        assert len(data["final_response"]) > 0
        assert data["final_response"] != "You said: Hello, how are you?"  # Not stub

@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "ollama" in data
        assert "lmstudio" in data
```

### 5.2 Manual Integration Tests

1. **Start Ollama with model:**
   ```bash
   ollama run llama3:8b
   ```

2. **Start backend:**
   ```bash
   cd D:\AI\ARCHER_COMPLETE
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

3. **Test via curl:**
   ```bash
   curl -X POST http://localhost:8000/agent/invoke \
     -H "Content-Type: application/json" \
     -d '{"messages": [{"role": "user", "content": "What is the capital of France?"}]}'
   ```

4. **Expected Response:**
   ```json
   {
     "final_response": "The capital of France is Paris...",
     "control_plan": null
   }
   ```

5. **Test PC control detection:**
   ```bash
   curl -X POST http://localhost:8000/agent/invoke \
     -H "Content-Type: application/json" \
     -d '{"messages": [{"role": "user", "content": "Open YouTube"}]}'
   ```

6. **Expected Response:**
   ```json
   {
     "final_response": "I'll open YouTube for you...",
     "control_plan": {
       "requires_confirmation": true,
       "actions": [{"kind": "open_url", "params": {"url": "https://youtube.com"}, ...}]
     }
   }
   ```

### 5.3 GUI Integration Test

1. Start backend (as above)
2. Start GUI: `python gui_main.py`
3. Type a message in the console
4. Verify you get an actual AI response (not "You said: ...")
5. Try "Open YouTube" and verify confirmation dialog appears

---

## 6. ROLLBACK PLAN

If integration fails:

1. **Backup current main.py before changes:**
   ```bash
   copy main.py main.py.backup
   ```

2. **Restore if needed:**
   ```bash
   copy main.py.backup main.py
   ```

3. **The stub response will continue to work** - GUI won't break, just won't have real AI responses.

---

## 7. FILES TO MODIFY

| File | Action | Description |
|------|--------|-------------|
| `main.py` | MODIFY | Add LLMClient, update /agent/invoke |
| `requirements.txt` | MODIFY | Add `httpx>=0.25.0` if missing |
| `_env` | MODIFY | Add OLLAMA_URL, OLLAMA_MODEL, LMSTUDIO_URL, LMSTUDIO_MODEL |
| `.env` | CREATE/MODIFY | Copy from _env with actual values |

## 8. FILES TO NOT MODIFY

| File | Reason |
|------|--------|
| `master_graph.py` | Has broken imports, future integration |
| `graph.py` | Working PC control logic, separate concern |
| `main_window.py` | Already expects correct response format |
| `gui_main.py` | No changes needed |
| `state_manager.py` | Unrelated to LLM integration |

---

## 9. SUCCESS CRITERIA

- [ ] `/agent/invoke` returns actual LLM response (not stub)
- [ ] Ollama (GPU) is called first for conversation
- [ ] Falls back to LM Studio (CPU) if Ollama unavailable
- [ ] PC control intent detection still works
- [ ] GUI receives and displays AI responses
- [ ] No regressions in existing functionality
- [ ] Health endpoint shows LLM status
- [ ] Timeout handling works (no hung requests)

---

## 10. HANDOFF NOTES FOR NEXT DEVELOPER

After this integration is complete, the next priorities are:

1. **Fix master_graph.py imports** - Create proper module structure for full MCP
2. **Integrate LangGraph** - Replace simple LLM call with full agent routing
3. **Add Observer LLM calls** - Wire LM Studio (CPU) for passive monitoring
4. **Memory context injection** - Pull relevant memories into LLM context

---

## CONTACT

If you encounter issues not covered here, the key design decisions are:
- Ollama = GPU = Active conversation
- LM Studio = CPU = Passive/Observer
- Never share GPU VRAM between them
- main_window.py expects `{final_response, control_plan}` format
