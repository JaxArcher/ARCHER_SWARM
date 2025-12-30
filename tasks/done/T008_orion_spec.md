# T008: Phase 1 End-to-End Voice Integration

## Phase 1 | Critical Integration Sprint
**Priority:** CRITICAL
**Dependencies:** T001, T002, T003, T005

---

## Overview

Connect all Phase 1 voice components into a **fully functional conversational loop**. Currently, components exist in isolation. This task creates the orchestration layer that enables:

```
User Says Wake Word → Voice Auth → STT → LLM Processing → TTS Response (with fillers)
```

**Target Latency:** <1 second from user speech end to TTS start

---

## Current State Analysis

### Existing Components ✅
- **Wake Word:** `src/voice/wake_word.py` - Detects "Alexa" trigger
- **VAD:** `src/voice/vad.py` - Silero VAD for speech detection
- **Voice Auth:** `src/voice/voice_auth.py` - SpeechBrain speaker verification with session management
- **TTS:** `src/voice/tts.py` - Streaming TTS (placeholder for IndexTTS)
- **Fillers:** `src/voice/fillers.py` - Emotive filler sounds

### Current Pipeline (INCOMPLETE) ❌
`src/voice/voice_pipeline.py` currently:
1. Listens for audio
2. Runs VAD
3. Detects wake word
4. **STOPS** → No STT, no LLM, no response

---

## Technical Requirements

### 1. State Machine Architecture

Implement a robust state machine in `VoicePipeline`:

```python
States:
- IDLE: Waiting for wake word
- AUTHENTICATING: Running voice auth (if required)
- LISTENING: Recording user speech (VAD-based)
- PROCESSING: STT + LLM inference (with fillers)
- SPEAKING: TTS output
- INTERRUPTED: User interrupted ARCHER
```

**Transitions:**
- `IDLE → AUTHENTICATING`: Wake word detected
- `AUTHENTICATING → LISTENING`: Auth success OR auth not required
- `LISTENING → PROCESSING`: VAD detects end of speech
- `PROCESSING → SPEAKING`: LLM response ready
- `SPEAKING → IDLE`: TTS complete OR interrupted
- `ANY → INTERRUPTED`: User says "STOP" or new speech detected

### 2. Speech-to-Text Integration

**Requirements:**
- Use `faster-whisper` (GPU-accelerated)
- Model: `base.en` (from `.env`)
- Input: Accumulated audio buffer from VAD
- Output: Transcribed text string

**Implementation:**
```python
# src/voice/stt.py
from faster_whisper import WhisperModel

class SpeechToText:
    def __init__(self, model_name, device, compute_type):
        self.model = WhisperModel(model_name, device=device, compute_type=compute_type)

    def transcribe(self, audio_array: np.ndarray) -> str:
        # Convert 16kHz int16 numpy array to whisper format
        # Return transcribed text
```

### 3. LLM Router Integration

**Requirements:**
- Route requests to appropriate models based on `.env` configuration
- Support both local and cloud models
- Use `ASSISTANT_MODEL` for conversational responses
- Use `VERIFICATION_MODEL` for critical action confirmation

**Model Routing Logic:**
```python
# src/llm/router.py
class LLMRouter:
    def __init__(self):
        # Read ASSISTANT_MODEL, VERIFICATION_MODEL from .env
        # Initialize connectors (Anthropic, Google, Local)

    def get_response(self, user_text: str, context: dict) -> str:
        # Route to ASSISTANT_MODEL
        # Return AI response text

    def verify_action(self, proposed_action: str) -> bool:
        # Route to VERIFICATION_MODEL (different family)
        # Return approval boolean
```

**Fallback Handling:**
- If local model unavailable, use cloud fallback (if enabled)
- If all models unavailable, return canned error message via TTS

### 4. Audio Buffer Management

**Requirements:**
- Accumulate audio during `LISTENING` state
- Use VAD trailing silence detection (400ms from `.env`)
- Maximum recording: 10 seconds (prevent memory overflow)
- Clear buffer on state reset

**Implementation:**
```python
class AudioBuffer:
    def __init__(self, sample_rate=16000):
        self.buffer = []
        self.max_duration = 10.0  # seconds

    def append(self, frame: np.ndarray):
        self.buffer.append(frame)
        if self.get_duration() > self.max_duration:
            self.trim_oldest()

    def get_audio(self) -> np.ndarray:
        return np.concatenate(self.buffer)

    def clear(self):
        self.buffer = []
```

### 5. Filler Audio Integration

**Requirements:**
- Trigger filler if LLM latency > 600ms
- Play ONE filler sound ("Hmm...", "Let me think...")
- Don't spam fillers (max 1 per response)
- Stop filler when LLM response ready

**Integration Point:**
```python
# In PROCESSING state:
filler_timer = threading.Timer(0.6, self._play_filler)
filler_timer.start()

# When LLM responds:
filler_timer.cancel()
self._stop_filler()
self._start_tts(response_text)
```

### 6. Voice Authentication Flow

**Requirements:**
- Check if authenticated session exists (10s timeout)
- If NOT authenticated AND command is sensitive → request voice auth
- If authenticated → proceed to STT/LLM
- Non-sensitive commands skip auth

**Session Management:**
```python
def _check_auth_required(self, transcribed_text: str) -> bool:
    # Simple heuristic for now
    sensitive_keywords = ["buy", "sell", "delete", "transfer", "execute"]
    return any(kw in transcribed_text.lower() for kw in sensitive_keywords)

def _handle_wake_word(self):
    if self.auth.get_authenticated_user():
        self.state = State.LISTENING
    else:
        # For MVP: Skip auth, go straight to listening
        # TODO: Implement auth challenge in future sprint
        self.state = State.LISTENING
```

### 7. Event Bus Integration

**Requirements:**
- Publish state changes to event bus
- Enable future agents to react to conversation events

**Events to Publish:**
```python
bus.publish("voice.wake_word", {"timestamp": time.time()})
bus.publish("voice.user_speech_start", {})
bus.publish("voice.user_speech_end", {"text": transcribed_text})
bus.publish("voice.assistant_response_start", {"text": response})
bus.publish("voice.assistant_response_end", {})
bus.publish("voice.interrupted", {})
```

---

## Deliverables

### New Files
1. `src/voice/stt.py` - Faster-Whisper integration
2. `src/llm/__init__.py` - LLM package
3. `src/llm/router.py` - Model routing and connectors
4. `src/llm/connectors.py` - API clients (Anthropic, Google, Local)
5. `src/voice/audio_buffer.py` - Audio accumulation logic

### Modified Files
1. `src/voice/voice_pipeline.py` - Complete state machine implementation
2. `src/main.py` - Ensure pipeline starts correctly
3. `.env` - Add any missing LLM configuration

### Tests
1. `tests/test_stt.py` - Whisper integration tests
2. `tests/test_llm_router.py` - Model routing tests
3. `tests/integration/test_e2e_pipeline.py` - End-to-end conversation test

---

## Success Criteria

### Functional Requirements ✅
- [ ] Wake word triggers conversation flow
- [ ] User speech is transcribed correctly
- [ ] LLM generates coherent responses
- [ ] TTS speaks the response
- [ ] Filler plays if LLM takes >600ms
- [ ] Pipeline returns to IDLE after response

### Performance Requirements ✅
- [ ] Total latency (speech end → TTS start): <1 second
- [ ] Whisper transcription: <300ms for typical utterance
- [ ] LLM response generation: <500ms (cloud) or <800ms (local)
- [ ] No audio dropouts or buffer overflow

### Quality Requirements ✅
- [ ] Graceful fallback if LLM unavailable
- [ ] No crashes on unexpected input
- [ ] Proper logging at each stage
- [ ] Event bus publishes all state changes

---

## Implementation Notes

### Phase 1: Minimum Viable Pipeline
1. **Skip voice auth for now** (go straight to listening)
2. **Use cloud LLM** (Anthropic Claude) for reliability
3. **Simple state machine** (IDLE → LISTENING → PROCESSING → SPEAKING → IDLE)
4. **No interruption handling yet** (save for T009)

### Phase 2: Enhancements (Future Sprints)
- Add voice auth challenge flow
- Add interruption (barge-in) support
- Add local LLM support
- Add conversation context/memory

---

## Control Block

```archer-control
action: create_task
task_id: T008
phase: 1
status: backlog
priority: critical
estimated_effort: high
assign_to: [Dev-A1, Dev-A2]
```

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    VOICE PIPELINE                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  [IDLE]                                                  │
│    ↓ (wake word detected)                               │
│  [LISTENING] ← VAD accumulates audio                     │
│    ↓ (silence detected)                                 │
│  [PROCESSING]                                            │
│    ├─→ STT (faster-whisper) → transcript                │
│    ├─→ LLM Router → response text                       │
│    └─→ Filler Audio (if >600ms)                         │
│    ↓                                                     │
│  [SPEAKING] ← TTS streams response                       │
│    ↓ (complete)                                          │
│  [IDLE]                                                  │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

**Orion Note:** This is the CRITICAL PATH for Phase 1 completion. All other tasks depend on this working pipeline.
