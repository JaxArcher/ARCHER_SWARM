# =============================================================================
# File: ARCHER/backend/main.py
# FastAPI backend with Ollama (GPU) integration for active conversation
# LM Studio (CPU) available as fallback for passive/observer tasks
# =============================================================================
from __future__ import annotations

import os
import logging
from datetime import datetime, timedelta
from typing import Any, Optional, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
import httpx

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -------- LLM Configuration -----------
# Ollama (GPU) - Primary for active conversation
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:8b")

# LM Studio (CPU) - Fallback / Observer tasks
LMSTUDIO_URL = os.getenv("LMSTUDIO_URL", "http://169.254.123.237:1234/v1")
LMSTUDIO_MODEL = os.getenv("LMSTUDIO_MODEL", "llama-3.2-1b-instruct")

# -------- optional mem0 -----------
try:
    from mem0 import MemoryClient
    _HAS_MEM0 = True
except Exception:
    _HAS_MEM0 = False

MEM = None
if _HAS_MEM0:
    try:
        MEM = MemoryClient()
    except Exception:
        MEM = None

# App will be created after lifespan function is defined

# ---------------- Models ----------------
class ChatMessage(BaseModel):
    role: str
    content: str

class InvokeRequest(BaseModel):
    messages: List[ChatMessage]

class ControlAction(BaseModel):
    kind: str
    params: dict = Field(default_factory=dict)
    reason: Optional[str] = None
    risk: Optional[str] = None

class ControlPlan(BaseModel):
    requires_confirmation: bool = False
    actions: List[ControlAction] = Field(default_factory=list)

class InvokeResponse(BaseModel):
    final_response: str
    control_plan: Optional[ControlPlan] = None

class PassiveLog(BaseModel):
    model_config = ConfigDict(extra="allow")
    kind: str
    value: Any = None
    meta: Optional[dict] = None

class Reminder(BaseModel):
    id: int
    text: str
    time: str
    completed: bool = False

# ---------------- LLM Client ----------------
class LLMClient:
    """Unified LLM client with Ollama (GPU) primary, LM Studio (CPU) fallback"""
    
    def __init__(self):
        self.http_client = httpx.AsyncClient(timeout=180.0)
        self.system_prompt = """You are ARCHER, an advanced AI personal assistant.
You are helpful, friendly, and concise. You can help with:
- General questions and conversation
- PC control (opening apps, URLs, adjusting volume)
- Setting reminders
- Providing emotional support when needed

When the user wants to open something, control their PC, or set a reminder,
identify that intent clearly. Be conversational and natural."""

    async def chat_ollama(self, messages: List[dict]) -> str:
        """Call Ollama API (GPU) for chat completion"""
        try:
            # Format messages for Ollama
            ollama_messages = []
            
            # Add system prompt
            ollama_messages.append({
                "role": "system",
                "content": self.system_prompt
            })
            
            # Add conversation history
            for msg in messages:
                ollama_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            payload = {
                "model": OLLAMA_MODEL,
                "messages": ollama_messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 512
                }
            }
            
            response = await self.http_client.post(
                f"{OLLAMA_URL}/api/chat",
                json=payload
            )
            response.raise_for_status()
            
            data = response.json()
            return data.get("message", {}).get("content", "")
            
        except Exception as e:
            logger.error(f"Ollama request failed: {e}")
            raise

    async def chat_lmstudio(self, messages: List[dict]) -> str:
        """Call LM Studio API (CPU) as fallback"""
        try:
            # Format for OpenAI-compatible API
            api_messages = [{"role": "system", "content": self.system_prompt}]
            for msg in messages:
                api_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            payload = {
                "model": LMSTUDIO_MODEL,
                "messages": api_messages,
                "temperature": 0.7,
                "max_tokens": 512,
                "stream": False
            }
            
            # Try with and without authorization header
            try:
                response = await self.http_client.post(
                    f"{LMSTUDIO_URL}/chat/completions",
                    json=payload,
                    headers={"Authorization": "Bearer lm-studio"},
                    timeout=30.0
                )
            except Exception as auth_error:
                # Try without authorization header
                response = await self.http_client.post(
                    f"{LMSTUDIO_URL}/chat/completions",
                    json=payload,
                    timeout=30.0
                )
            response.raise_for_status()
            
            data = response.json()
            return data["choices"][0]["message"]["content"]
            
        except Exception as e:
            logger.error(f"LM Studio request failed: {e}")
            raise

    async def chat(self, messages: List[dict]) -> str:
        """
        Get chat response - tries Ollama (GPU) first, falls back to LM Studio (CPU)
        """
        # Try Ollama (GPU) first
        try:
            logger.info(f"Calling Ollama ({OLLAMA_MODEL}) on GPU...")
            response = await self.chat_ollama(messages)
            logger.info("Ollama response received")
            return response
        except Exception as e:
            logger.warning(f"Ollama failed, trying LM Studio fallback: {e}")
        
        # Fallback to LM Studio (CPU)
        try:
            logger.info(f"Calling LM Studio ({LMSTUDIO_MODEL}) on CPU...")
            response = await self.chat_lmstudio(messages)
            logger.info("LM Studio response received")
            return response
        except Exception as e:
            logger.error(f"Both LLM backends failed: {e}")
            return "I'm having trouble connecting to my language models right now. Please check that Ollama or LM Studio is running."

    async def close(self):
        await self.http_client.aclose()

# Create singleton LLM client
llm_client = LLMClient()

# ---------------- Intent Detection ----------------
def detect_intent(text: str) -> tuple[str, Optional[ControlPlan]]:
    """
    Simple rule-based intent detection for PC control actions.
    Returns (intent, control_plan)
    """
    text_lower = text.lower()
    
    # URL/Website opening
    if any(phrase in text_lower for phrase in ["open youtube", "open google", "open amazon", "open reddit"]):
        # Extract the site name
        for site, url in [
            ("youtube", "https://www.youtube.com"),
            ("google", "https://www.google.com"),
            ("amazon", "https://www.amazon.com"),
            ("reddit", "https://www.reddit.com"),
            ("twitter", "https://twitter.com"),
            ("github", "https://github.com"),
        ]:
            if site in text_lower:
                return "pc_control", ControlPlan(
                    requires_confirmation=True,
                    actions=[ControlAction(
                        kind="open_url",
                        params={"url": url},
                        reason=f"Open {site}",
                        risk="low"
                    )]
                )
    
    # Generic URL detection
    if "open http" in text_lower or "open https" in text_lower or "visit " in text_lower:
        import re
        url_match = re.search(r'(https?://[^\s]+)', text)
        if url_match:
            return "pc_control", ControlPlan(
                requires_confirmation=True,
                actions=[ControlAction(
                    kind="open_url",
                    params={"url": url_match.group(1)},
                    reason="Open requested URL",
                    risk="low"
                )]
            )
    
    # App launching
    if any(phrase in text_lower for phrase in ["open ", "launch ", "start "]):
        for app in ["notepad", "calculator", "spotify", "discord", "chrome", "firefox", "edge"]:
            if app in text_lower:
                return "pc_control", ControlPlan(
                    requires_confirmation=True,
                    actions=[ControlAction(
                        kind="open_app",
                        params={"name": app},
                        reason=f"Launch {app}",
                        risk="low"
                    )]
                )
    
    # Volume control
    if "volume" in text_lower:
        import re
        vol_match = re.search(r'volume\s*(\d+)', text_lower)
        if vol_match:
            level = min(100, max(0, int(vol_match.group(1))))
            return "pc_control", ControlPlan(
                requires_confirmation=True,
                actions=[ControlAction(
                    kind="volume_set",
                    params={"level": level},
                    reason=f"Set volume to {level}%",
                    risk="low"
                )]
            )
    
    if "mute" in text_lower:
        mute = "unmute" not in text_lower
        return "pc_control", ControlPlan(
            requires_confirmation=True,
            actions=[ControlAction(
                kind="volume_mute",
                params={"mute": mute},
                reason="Toggle mute",
                risk="low"
            )]
        )
    
    # Reminder detection
    if "remind me" in text_lower or "set reminder" in text_lower or "set a reminder" in text_lower:
        return "set_reminder", None
    
    # Emotional support detection
    if any(word in text_lower for word in ["stressed", "anxious", "sad", "depressed", "lonely", "overwhelmed"]):
        return "therapist", None
    
    return "conversation", None

# ---------------- In-memory state ----------------
_REMINDERS: List[Reminder] = []
_next_rem_id = 1

def _seed_demo_reminder():
    global _next_rem_id, _REMINDERS
    t = (datetime.now() + timedelta(seconds=60)).strftime("%I:%M %p")
    _REMINDERS.append(Reminder(id=_next_rem_id, text="Stretch for a minute", time=t))
    _next_rem_id += 1

_seed_demo_reminder()

# ---------------- Lifespan Events (replacing deprecated on_event) ----------------
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global llm_router, parallel_verifier
    logger.info("ARCHER Backend starting...")
    logger.info(f"Ollama URL: {OLLAMA_URL}, Model: {OLLAMA_MODEL}")
    logger.info(f"LM Studio URL: {LMSTUDIO_URL}, Model: {LMSTUDIO_MODEL}")

    # Initialize LLM router
    llm_router = await create_llm_router(
        ollama_url=OLLAMA_URL, lm_studio_url=LMSTUDIO_URL
    )
    parallel_verifier = ParallelVerifier(llm_router)
    logger.info("LLM Router and Parallel Verifier initialized")
    
    yield
    
    # Shutdown
    await llm_client.close()


# Create the FastAPI app with lifespan
app = FastAPI(title="ARCHER Backend", version="0.2", lifespan=lifespan)

# ---------------- Routes ----------------

@app.get("/")
async def root():
    return {"status": "ARCHER Backend running", "version": "0.2"}

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "ollama_url": OLLAMA_URL,
        "lmstudio_url": LMSTUDIO_URL,
        "mem0_available": _HAS_MEM0 and MEM is not None
    }

@app.post("/agent/invoke", response_model=InvokeResponse)
async def agent_invoke(req: InvokeRequest):
    """
    Main conversation endpoint - calls Ollama (GPU) for response
    """
    if not req.messages:
        raise HTTPException(status_code=422, detail="messages cannot be empty")

    # Get last user message
    user_msgs = [m.content for m in req.messages if m.role == "user"]
    if not user_msgs:
        raise HTTPException(status_code=422, detail="No user message found")
    
    last_user_msg = user_msgs[-1]

    # Detect intent for PC control
    intent, plan = detect_intent(last_user_msg)

    # Convert messages to dict format for LLM
    messages_dict = [{"role": m.role, "content": m.content} for m in req.messages]

    # Get LLM response
    reply = await llm_client.chat(messages_dict)

    # mem0 write (best-effort)
    if MEM is not None:
        try:
            MEM.add(text=last_user_msg)
        except Exception as e:
            logger.warning(f"mem0 write failed: {e}")

    return InvokeResponse(final_response=reply, control_plan=plan)

@app.post("/agent/log_passive")
def log_passive(log: PassiveLog) -> dict:
    """Accept passive observation logs from GUI/Observer"""
    logger.debug(f"Passive log: {log.kind} = {log.value}")
    return {"status": "ok", "received": log.model_dump()}

@app.get("/agent/reminders")
def list_reminders() -> List[Reminder]:
    """Get active reminders"""
    return [r for r in _REMINDERS if not r.completed]

@app.post("/agent/reminders/{rid}/complete")
def complete_reminder(rid: int) -> dict:
    """Mark reminder as completed"""
    for r in _REMINDERS:
        if r.id == rid:
            r.completed = True
            return {"status": "ok"}
    raise HTTPException(status_code=404, detail="Reminder not found")

@app.post("/agent/reminders")
def create_reminder(text: str, time: str) -> dict:
    """Create a new reminder"""
    global _next_rem_id
    reminder = Reminder(id=_next_rem_id, text=text, time=time)
    _REMINDERS.append(reminder)
    _next_rem_id += 1
    return {"status": "ok", "id": reminder.id}

@app.get("/agent/proactive")
def proactive_ping() -> dict:
    """Optional endpoint for periodic pings"""
    return {"status": "ok"}

# Initialize parallel verifier
try:
    from src.llm.parallel_verifier import ParallelVerifier, VerificationResult
    from src.llm.router import LLMRouter, create_llm_router
except ImportError as e:
    import sys
    import os
    # Try to add project root to path
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
        try:
            from src.llm.parallel_verifier import ParallelVerifier, VerificationResult
            from src.llm.router import LLMRouter, create_llm_router
        except ImportError:
            raise ImportError(f"Cannot import src modules: {e}. "
                           f"Please run: cd /mnt/d/ARCHER_SWARM && python backend/main.py")
    else:
        raise ImportError(f"Cannot import src modules: {e}. "
                           f"Please run: cd /mnt/d/ARCHER_SWARM && python backend/main.py")

# Global router instance
llm_router = None
parallel_verifier = None

# ---------------- Run with Uvicorn ----------------
if __name__ == "__main__":
    import uvicorn
    import os
    
    # Use environment variable for backend port with fallback to 8002
    # Default changed from 8000 to 8002 to avoid conflict with ChromaDB container (8001:8000)
    backend_port = int(os.getenv("ARCHER_BACKEND_PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=backend_port)