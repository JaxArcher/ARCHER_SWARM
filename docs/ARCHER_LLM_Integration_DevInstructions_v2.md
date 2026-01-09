# ARCHER LLM Integration - Complete Developer Instructions v2.0

## Developer Role: DEV-LLM - LLM Integration Specialist

**Date:** January 2026  
**Priority:** Critical  
**Project Location:** `D:\ARCHER_SWARM`  
**Estimated Effort:** 1-2 weeks

---

## EXECUTIVE SUMMARY

This document provides complete instructions for integrating ARCHER's LLM infrastructure with **parallel GPU/CPU verification** for hallucination detection. The key innovation is running queries through BOTH Ollama (GPU) and LM Studio (CPU) simultaneously, speaking the fast GPU response immediately, then correcting if the slower CPU response contradicts.

---

## ARCHITECTURE OVERVIEW

### LLM Service Configuration

| Service | Port | Device | Primary Use |
|---------|------|--------|-------------|
| **Ollama** | 11434 | GPU (RTX 5080) | Fast conversation, coding, reasoning |
| **LM Studio** | 1234 | CPU | Verification, observer, fallback |

### Key Design Principle
- **Ollama (GPU)** = Fast response (1-3 seconds) → Spoken immediately via TTS
- **LM Studio (CPU)** = Verification response (5-15 seconds) → Compared after TTS
- **Different model families** for verification (e.g., Llama checks Qwen, DeepSeek checks Llama)

---

## EXISTING INFRASTRUCTURE (Already Built)

Based on the architecture audit, these components **already exist** and should be **enhanced, not rebuilt**:

### LLM Connectors
| File | Purpose | Status |
|------|---------|--------|
| `src/llm/connectors/ollama_connector.py` | GPU LLM via Ollama | ✅ Exists |
| `src/llm/connectors/lm_studio_connector.py` | CPU LLM via LM Studio | ✅ Exists |
| `src/llm/router.py` | Routes queries to appropriate model | ✅ Exists (enhance) |
| `src/llm/verifier.py` | Action verification | ✅ Exists (enhance) |

### Response Comparison
| File | Purpose | Status |
|------|---------|--------|
| `src/services/response_comparison.py` | Compare responses, detect contradictions | ✅ Exists (use this!) |

### Backend
| File | Purpose | Status |
|------|---------|--------|
| `backend/main.py` | FastAPI server, `/agent/invoke` endpoint | ✅ Exists (enhance) |
| `backend/graph.py` | LangGraph agent routing | ✅ Exists |
| `backend/master_graph.py` | Full MCP orchestration | ✅ Exists (broken imports) |

---

## TASK 1: Verify Existing Connectors

### 1.1 Check Ollama Connector

**File:** `src/llm/connectors/ollama_connector.py`

Verify it has:
```python
class OllamaConnector:
    async def chat(self, messages: List[dict], model: str = None) -> str:
        # Should call http://localhost:11434/api/chat or /v1/chat/completions
```

If missing async chat method, add it using the existing structure.

### 1.2 Check LM Studio Connector

**File:** `src/llm/connectors/lm_studio_connector.py`

Verify it has:
```python
class LMStudioConnector:
    async def chat(self, messages: List[dict], model: str = None) -> str:
        # Should call http://localhost:1234/v1/chat/completions
```

---

## TASK 2: Enhance LLM Router for Parallel Execution

### 2.1 Update Router Configuration

**File:** `src/llm/router.py`

The router already has `WorkloadType` and `ModelRole`. Enhance to support parallel queries:

```python
# Add to src/llm/router.py

from enum import Enum
from typing import List, Dict, Tuple, Optional
import asyncio
from dataclasses import dataclass

class VerificationStrategy(Enum):
    NONE = "none"                    # No verification (commands, greetings)
    PARALLEL_CPU = "parallel_cpu"   # Run GPU + CPU in parallel
    DUAL_AGENT = "dual_agent"       # Two agents generate, third compares (coding)

@dataclass
class QueryCategory:
    category: str
    verification: VerificationStrategy
    gpu_model: str
    cpu_model: Optional[str] = None
    
# Query categorization rules
CATEGORY_RULES = {
    # No verification needed
    "command": QueryCategory("command", VerificationStrategy.NONE, "llama3:8b"),
    "greeting": QueryCategory("greeting", VerificationStrategy.NONE, "llama3:8b"),
    "image_gen": QueryCategory("image_gen", VerificationStrategy.NONE, "flux-schnell"),
    "mental_health": QueryCategory("mental_health", VerificationStrategy.NONE, "llama3:8b"),
    
    # Parallel GPU + CPU verification
    "factual": QueryCategory("factual", VerificationStrategy.PARALLEL_CPU, "llama3:8b", "qwen2.5:3b"),
    "conversation": QueryCategory("conversation", VerificationStrategy.PARALLEL_CPU, "llama3:8b", "deepseek-r1:1.5b"),
    "reasoning": QueryCategory("reasoning", VerificationStrategy.PARALLEL_CPU, "deepseek-r1:8b", "qwen2.5:3b"),
    
    # Dual agent verification (coding)
    "coding": QueryCategory("coding", VerificationStrategy.DUAL_AGENT, "qwen2.5-coder:7b", "deepseek-coder:6.7b"),
}

def categorize_query(query: str) -> QueryCategory:
    """Categorize query to determine verification strategy"""
    query_lower = query.lower()
    
    # Commands - no verification
    if any(word in query_lower for word in ["open", "launch", "volume", "mute", "close", "play"]):
        return CATEGORY_RULES["command"]
    
    # Greetings - no verification
    if any(word in query_lower for word in ["hello", "hi", "hey", "thanks", "bye", "goodbye"]):
        return CATEGORY_RULES["greeting"]
    
    # Image generation - no verification
    if any(word in query_lower for word in ["generate image", "draw", "picture of", "create image"]):
        return CATEGORY_RULES["image_gen"]
    
    # Mental health - no verification (don't interrupt empathy flow)
    if any(word in query_lower for word in ["stressed", "anxious", "depressed", "feeling", "sad", "lonely", "overwhelmed"]):
        return CATEGORY_RULES["mental_health"]
    
    # Coding - dual agent verification
    if any(word in query_lower for word in ["code", "function", "debug", "script", "program", "error", "bug"]):
        return CATEGORY_RULES["coding"]
    
    # Factual - parallel verification
    if any(word in query_lower for word in ["when", "what year", "who is", "how many", "what is the", "where is"]):
        return CATEGORY_RULES["factual"]
    
    # Reasoning - parallel verification
    if any(word in query_lower for word in ["analyze", "calculate", "prove", "explain why", "reason"]):
        return CATEGORY_RULES["reasoning"]
    
    # Default: conversation with parallel verification
    return CATEGORY_RULES["conversation"]
```

### 2.2 Add Parallel Query Execution

**File:** `src/llm/router.py` (add to existing class)

```python
class LLMRouter:
    # ... existing code ...
    
    async def parallel_query(
        self, 
        messages: List[dict],
        category: QueryCategory
    ) -> Tuple[str, Optional[str], bool]:
        """
        Execute query on GPU, optionally verify on CPU in parallel.
        
        Returns: (gpu_response, cpu_response, needs_correction)
        """
        if category.verification == VerificationStrategy.NONE:
            # No verification - just GPU
            gpu_response = await self.ollama.chat(messages, model=category.gpu_model)
            return gpu_response, None, False
        
        elif category.verification == VerificationStrategy.PARALLEL_CPU:
            # Run both in parallel
            gpu_task = asyncio.create_task(
                self.ollama.chat(messages, model=category.gpu_model)
            )
            cpu_task = asyncio.create_task(
                self.lmstudio.chat(messages, model=category.cpu_model)
            )
            
            # Wait for GPU first (it's faster)
            gpu_response = await gpu_task
            
            # Return GPU response immediately, CPU continues in background
            # The caller will await cpu_task separately after TTS
            return gpu_response, cpu_task, False
        
        elif category.verification == VerificationStrategy.DUAL_AGENT:
            # Coding: two agents generate, compare
            return await self._dual_agent_query(messages, category)
        
        return "", None, False
    
    async def _dual_agent_query(
        self, 
        messages: List[dict], 
        category: QueryCategory
    ) -> Tuple[str, Optional[str], bool]:
        """Two coding agents generate solutions, then compare"""
        # Run both coding models
        agent1_task = asyncio.create_task(
            self.ollama.chat(messages, model=category.gpu_model)
        )
        agent2_task = asyncio.create_task(
            self.ollama.chat(messages, model=category.cpu_model)  # Could also use LM Studio
        )
        
        response1, response2 = await asyncio.gather(agent1_task, agent2_task)
        
        # Compare responses using existing comparison module
        from src.services.response_comparison import compare_responses
        comparison = compare_responses(response1, response2)
        
        if comparison.get("contradictions"):
            # Synthesize best parts or return with warning
            return response1, response2, True
        
        return response1, response2, False
```

---

## TASK 3: Implement Parallel Verification Flow

### 3.1 Create Verification Handler

**File:** `src/llm/parallel_verifier.py` (NEW FILE)

```python
"""
Parallel Verification System for ARCHER

Flow:
1. Query arrives
2. GPU generates response (fast, 1-3s)
3. TTS speaks GPU response immediately
4. CPU generates response in parallel (slow, 5-15s)
5. After TTS finishes, compare responses
6. If contradiction: TTS speaks correction
"""

import asyncio
from typing import Tuple, Optional, Callable, Awaitable
from dataclasses import dataclass
from src.llm.router import LLMRouter, categorize_query, VerificationStrategy
from src.services.response_comparison import compare_responses, detect_contradictions

@dataclass
class VerificationResult:
    gpu_response: str
    cpu_response: Optional[str]
    has_contradiction: bool
    correction_text: Optional[str]
    category: str

class ParallelVerifier:
    """Handles parallel GPU/CPU query execution with verification"""
    
    def __init__(self, router: LLMRouter):
        self.router = router
        self._pending_verification: Optional[asyncio.Task] = None
    
    async def query_with_verification(
        self,
        messages: list,
        on_gpu_ready: Callable[[str], Awaitable[None]],  # Called when GPU response ready (trigger TTS)
        on_tts_complete: Callable[[], Awaitable[None]] = None,  # Called when TTS finishes
    ) -> VerificationResult:
        """
        Execute query with parallel verification.
        
        Args:
            messages: Chat messages
            on_gpu_ready: Async callback when GPU response is ready (start TTS)
            on_tts_complete: Async callback when TTS finishes speaking
        
        Returns:
            VerificationResult with responses and contradiction status
        """
        # Get last user message for categorization
        user_query = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_query = msg.get("content", "")
                break
        
        # Categorize the query
        category = categorize_query(user_query)
        
        if category.verification == VerificationStrategy.NONE:
            # No verification needed - simple flow
            gpu_response = await self.router.ollama.chat(messages, model=category.gpu_model)
            await on_gpu_ready(gpu_response)
            return VerificationResult(
                gpu_response=gpu_response,
                cpu_response=None,
                has_contradiction=False,
                correction_text=None,
                category=category.category
            )
        
        elif category.verification == VerificationStrategy.PARALLEL_CPU:
            return await self._parallel_cpu_verification(
                messages, category, on_gpu_ready, on_tts_complete
            )
        
        elif category.verification == VerificationStrategy.DUAL_AGENT:
            return await self._dual_agent_verification(
                messages, category, on_gpu_ready
            )
        
        # Fallback
        gpu_response = await self.router.ollama.chat(messages, model="llama3:8b")
        await on_gpu_ready(gpu_response)
        return VerificationResult(
            gpu_response=gpu_response,
            cpu_response=None,
            has_contradiction=False,
            correction_text=None,
            category="unknown"
        )
    
    async def _parallel_cpu_verification(
        self,
        messages: list,
        category,
        on_gpu_ready: Callable,
        on_tts_complete: Callable
    ) -> VerificationResult:
        """Run GPU and CPU in parallel, verify after TTS"""
        
        # Start BOTH queries simultaneously
        gpu_task = asyncio.create_task(
            self.router.ollama.chat(messages, model=category.gpu_model)
        )
        cpu_task = asyncio.create_task(
            self.router.lmstudio.chat(messages, model=category.cpu_model)
        )
        
        # Wait for GPU (fast) - this is what we speak
        gpu_response = await gpu_task
        
        # Trigger TTS immediately with GPU response
        await on_gpu_ready(gpu_response)
        
        # Wait for TTS to finish (if callback provided)
        if on_tts_complete:
            await on_tts_complete()
        
        # Now wait for CPU verification to complete
        cpu_response = await cpu_task
        
        # Compare the two responses
        has_contradiction, correction = self._check_contradiction(
            gpu_response, cpu_response
        )
        
        return VerificationResult(
            gpu_response=gpu_response,
            cpu_response=cpu_response,
            has_contradiction=has_contradiction,
            correction_text=correction,
            category=category.category
        )
    
    async def _dual_agent_verification(
        self,
        messages: list,
        category,
        on_gpu_ready: Callable
    ) -> VerificationResult:
        """Two coding agents generate, compare results"""
        
        # Both agents generate solutions
        agent1_task = asyncio.create_task(
            self.router.ollama.chat(messages, model=category.gpu_model)
        )
        agent2_task = asyncio.create_task(
            self.router.ollama.chat(messages, model=category.cpu_model or "deepseek-coder:6.7b")
        )
        
        # Wait for both
        response1, response2 = await asyncio.gather(agent1_task, agent2_task)
        
        # For coding, we want to compare and potentially synthesize
        comparison = compare_responses(response1, response2)
        
        # Use the first response but note if there are differences
        if comparison.get("consistency_score", 1.0) < 0.7:
            # Significant differences - mention both approaches
            combined = f"{response1}\n\n---\n\nAlternative approach:\n{response2}"
            await on_gpu_ready(combined)
            return VerificationResult(
                gpu_response=response1,
                cpu_response=response2,
                has_contradiction=True,
                correction_text="I generated two different approaches. Review both above.",
                category=category.category
            )
        
        await on_gpu_ready(response1)
        return VerificationResult(
            gpu_response=response1,
            cpu_response=response2,
            has_contradiction=False,
            correction_text=None,
            category=category.category
        )
    
    def _check_contradiction(
        self, 
        gpu_response: str, 
        cpu_response: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if GPU and CPU responses contradict each other.
        Uses existing response_comparison module.
        """
        # Use existing comparison module
        result = compare_responses(gpu_response, cpu_response)
        
        contradictions = result.get("contradictions", [])
        consistency = result.get("consistency_score", 1.0)
        
        if contradictions or consistency < 0.6:
            # Found contradiction - generate correction
            correction = f"Actually, I need to correct myself. {cpu_response}"
            return True, correction
        
        return False, None
```

---

## TASK 4: Update Backend API

### 4.1 Enhance /agent/invoke Endpoint

**File:** `backend/main.py`

Update the endpoint to use parallel verification:

```python
# Add imports at top
from src.llm.parallel_verifier import ParallelVerifier, VerificationResult
from src.llm.router import LLMRouter

# Initialize router and verifier (after app creation)
router = LLMRouter()
verifier = ParallelVerifier(router)

# TTS callback placeholder (will be connected to actual TTS)
async def speak_response(text: str):
    """Send text to TTS service"""
    # This will be connected to Chatterbox TTS
    # For now, just log
    logger.info(f"TTS would speak: {text[:100]}...")

# TTS complete event
tts_complete_event = asyncio.Event()

async def on_tts_complete():
    """Called when TTS finishes speaking"""
    tts_complete_event.set()

@app.post("/agent/invoke", response_model=InvokeResponse)
async def agent_invoke(req: InvokeRequest):
    """
    Main conversation endpoint with parallel verification.
    
    Flow:
    1. Categorize query
    2. Run GPU + CPU in parallel (if verification needed)
    3. Return GPU response immediately
    4. Compare after TTS, include correction if needed
    """
    if not req.messages:
        raise HTTPException(status_code=422, detail="messages cannot be empty")
    
    # Convert to dict format
    messages_dict = [{"role": m.role, "content": m.content} for m in req.messages]
    
    # Get last user message for intent detection
    last_user_msg = ""
    for msg in reversed(req.messages):
        if msg.role == "user":
            last_user_msg = msg.content
            break
    
    # Detect PC control intent (unchanged)
    plan = detect_intent(last_user_msg)
    
    # Reset TTS event
    tts_complete_event.clear()
    
    # Run query with parallel verification
    result = await verifier.query_with_verification(
        messages=messages_dict,
        on_gpu_ready=speak_response,
        on_tts_complete=on_tts_complete
    )
    
    # Build response
    final_response = result.gpu_response
    
    # If there was a contradiction, append correction
    if result.has_contradiction and result.correction_text:
        final_response = f"{result.gpu_response}\n\n[Correction]: {result.correction_text}"
    
    # Memory integration (best-effort)
    if MEM is not None:
        try:
            MEM.add(text=last_user_msg)
        except Exception:
            pass
    
    return InvokeResponse(
        final_response=final_response,
        control_plan=plan,
        verification_status={
            "category": result.category,
            "verified": result.cpu_response is not None,
            "had_contradiction": result.has_contradiction
        }
    )
```

### 4.2 Update Response Model

**File:** `backend/main.py` (update InvokeResponse)

```python
class InvokeResponse(BaseModel):
    final_response: str
    control_plan: Optional[ControlPlan] = None
    verification_status: Optional[dict] = None  # NEW: verification metadata
```

---

## TASK 5: Wire TTS Integration

### 5.1 Connect to Chatterbox TTS

**File:** `src/voice/tts.py` (already exists, verify integration)

The TTS system should expose:
```python
async def speak_async(text: str) -> asyncio.Event:
    """Speak text and return event that fires when done"""
```

### 5.2 Update Verification Flow with Real TTS

```python
# In parallel_verifier.py or main.py

from src.voice.tts import get_tts_manager

tts = get_tts_manager()

async def speak_response(text: str):
    """Send text to Chatterbox TTS"""
    await tts.speak_async(text)

async def speak_correction(text: str):
    """Speak correction after main response"""
    # Small pause for natural flow
    await asyncio.sleep(0.5)
    await tts.speak_async(text)
```

---

## TASK 6: Environment Configuration

### 6.1 Update .env File

**File:** `D:\ARCHER_SWARM\.env`

```bash
# ========== LLM Configuration ==========

# Ollama (GPU) - Primary conversation
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3:8b

# LM Studio (CPU) - Verification and observer
LMSTUDIO_URL=http://localhost:1234/v1
LMSTUDIO_MODEL=qwen2.5:3b

# Verification settings
VERIFICATION_ENABLED=true
VERIFICATION_MODEL=qwen2.5:3b  # Different family than primary for cross-checking

# ========== Model Assignments ==========

# Conversation (GPU)
CONVERSATION_MODEL=llama3:8b

# Coding (GPU - swapped on demand)
CODING_MODEL=qwen2.5-coder:7b
CODING_MODEL_ALT=deepseek-coder:6.7b

# Reasoning (GPU - swapped on demand)
REASONING_MODEL=deepseek-r1:8b

# Verification (CPU)
VERIFICATION_CPU_MODEL=qwen2.5:3b

# ========== TTS Configuration ==========
TTS_ENGINE=chatterbox
TTS_URL=http://localhost:5500

# ========== STT Configuration ==========
FAST_WHISPER_MODEL=base.en
FAST_WHISPER_DEVICE=cuda
FAST_WHISPER_COMPUTE_TYPE=float16
```

---

## TASK 7: Model Setup

### 7.1 Pull Ollama Models (GPU)

```bash
# Primary conversation
ollama pull llama3:8b

# Coding
ollama pull qwen2.5-coder:7b
ollama pull deepseek-coder:6.7b

# Reasoning
ollama pull deepseek-r1:8b
```

### 7.2 Setup LM Studio Models (CPU)

1. Open LM Studio
2. Download models:
   - `qwen2.5:3b` (verification)
   - `deepseek-r1:1.5b` (alternative verification)
3. **Critical:** Settings → GPU Offload Layers → **0** (CPU only)
4. Start server on port 1234

---

## TASK 8: Testing

### 8.1 Unit Tests

**File:** `tests/test_parallel_verification.py` (NEW)

```python
import pytest
import asyncio
from src.llm.parallel_verifier import ParallelVerifier
from src.llm.router import LLMRouter, categorize_query, VerificationStrategy

def test_query_categorization():
    # Commands - no verification
    assert categorize_query("open YouTube").verification == VerificationStrategy.NONE
    
    # Factual - parallel verification
    assert categorize_query("when was the iPhone released").verification == VerificationStrategy.PARALLEL_CPU
    
    # Coding - dual agent
    assert categorize_query("write a Python function").verification == VerificationStrategy.DUAL_AGENT
    
    # Mental health - no verification
    assert categorize_query("I'm feeling stressed").verification == VerificationStrategy.NONE

@pytest.mark.asyncio
async def test_parallel_verification_flow():
    router = LLMRouter()
    verifier = ParallelVerifier(router)
    
    responses_received = []
    
    async def mock_on_ready(text):
        responses_received.append(text)
    
    result = await verifier.query_with_verification(
        messages=[{"role": "user", "content": "What year did WW2 end?"}],
        on_gpu_ready=mock_on_ready
    )
    
    assert result.gpu_response != ""
    assert result.category == "factual"
    assert len(responses_received) == 1
```

### 8.2 Manual Testing

```bash
# 1. Start Ollama
ollama serve

# 2. Start LM Studio (GUI, port 1234, GPU offload = 0)

# 3. Start Chatterbox TTS
docker start chatterbox

# 4. Start backend
cd D:\ARCHER_SWARM
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

# 5. Test query
curl -X POST http://localhost:8000/agent/invoke \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "What year was the Eiffel Tower built?"}]}'

# Expected: Response with verification_status showing category="factual", verified=true
```

---

## QUERY FLOW SUMMARY

```
┌─────────────────────────────────────────────────────────────────┐
│                    ARCHER Query Flow v2.0                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  [User: "When was the Eiffel Tower built?"]                     │
│       │                                                          │
│       ▼                                                          │
│  ┌──────────────┐                                               │
│  │  Categorize  │ → "factual" → PARALLEL_CPU verification       │
│  └──────┬───────┘                                               │
│         │                                                        │
│         ├─────────────────────┬──────────────────────┐          │
│         ▼                     ▼                      │          │
│  ┌─────────────┐       ┌─────────────┐               │          │
│  │   Ollama    │       │  LM Studio  │               │          │
│  │   (GPU)     │       │   (CPU)     │               │          │
│  │  llama3:8b  │       │  qwen2.5:3b │               │          │
│  └──────┬──────┘       └──────┬──────┘               │          │
│         │                     │                      │          │
│    ~1.5 sec               ~8 sec                     │          │
│         │                     │                      │          │
│         ▼                     │                      │          │
│  ┌─────────────┐              │                      │          │
│  │  Chatterbox │              │                      │          │
│  │     TTS     │              │ (still running)      │          │
│  │  "1889..."  │              │                      │          │
│  └──────┬──────┘              │                      │          │
│         │                     │                      │          │
│    ~3 sec (speaking)          │                      │          │
│         │                     │                      │          │
│         ▼                     ▼                      │          │
│  ┌─────────────────────────────────────┐             │          │
│  │         Compare Responses           │             │          │
│  │  GPU: "...completed in 1889"        │             │          │
│  │  CPU: "...completed in 1889"        │             │          │
│  └──────────────┬──────────────────────┘             │          │
│                 │                                    │          │
│        ┌────────┴────────┐                           │          │
│        ▼                 ▼                           │          │
│   [MATCH]           [CONTRADICT]                     │          │
│   (silent)               │                           │          │
│                          ▼                           │          │
│                   TTS: "Actually, I need             │          │
│                   to correct myself..."              │          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## FILES TO CREATE/MODIFY

| File | Action | Description |
|------|--------|-------------|
| `src/llm/parallel_verifier.py` | **CREATE** | Parallel verification logic |
| `src/llm/router.py` | **MODIFY** | Add categorization, parallel query support |
| `backend/main.py` | **MODIFY** | Update /agent/invoke with verification |
| `.env` | **MODIFY** | Add verification config |
| `tests/test_parallel_verification.py` | **CREATE** | Unit tests |

## FILES TO NOT MODIFY

| File | Reason |
|------|--------|
| `src/services/response_comparison.py` | Already works, just use it |
| `src/llm/connectors/*.py` | Already work, just verify |
| `src/voice/tts.py` | Works, just integrate |
| `backend/master_graph.py` | Broken imports, fix later |

---

## SUCCESS CRITERIA

- [ ] GPU (Ollama) responds in <3 seconds
- [ ] TTS speaks GPU response immediately
- [ ] CPU (LM Studio) verification runs in parallel
- [ ] Contradictions detected and corrections spoken
- [ ] Commands/greetings skip verification (fast path)
- [ ] Coding queries use dual-agent comparison
- [ ] Mental health queries skip verification (empathy flow)
- [ ] All tests pass
- [ ] No regressions in existing functionality

---

## NEXT PHASE (After This Integration)

1. **Fix master_graph.py imports** - Full LangGraph MCP
2. **Integrate coding dual-agent** - Two CLI agents + code review LLM
3. **Add streaming TTS** - Start speaking before full response
4. **Observer integration** - Wire LM Studio for passive monitoring
5. **Memory context injection** - Pull relevant memories into prompts

---

*Document Version: 2.0*
*Last Updated: January 2026*
*Author: Claude (Anthropic)*
