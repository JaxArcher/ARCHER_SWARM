# T005: Streaming TTS & Conversational Fillers

## Phase 1 | Sprint 1.3

## Overview
Implement a low-latency Text-to-Speech (TTS) engine using **IndexTTS** (primary) or **Coqui TTS** (fallback). The system must support sentence-level streaming to minimize perceived latency and inject "Filler Audio" (e.g., "Hmm", "One moment") if processing takes longer than 600ms.

## Technical Requirements

### 1. TTS Engine Class
**Location:** `src/voice/tts.py`

**Core Responsibilities:**
* Load TTS Model (IndexTTS or Coqui) on GPU (RTX 5080).
* **Streaming:** Accept a generator/iterator of text chunks, not just full strings.
* **Audio Output:** Play audio immediately as sentences are ready (using `sounddevice`).
* **Event Emitting:** Fire `TTS_STARTED` and `TTS_FINISHED` events (for future GUI/Orb sync).

### 2. Filler Audio Logic (The "Human" Element)
**Location:** `src/voice/fillers.py`

**Logic:**
* Maintain a small library of .wav files: "Hmm...", "Let's see...", "Thinking..."
* **Latency Budget:** If the LLM takes >600ms to generate the first token, play a random filler immediately.
* **Non-Blocking:** Filler audio must play asynchronously so it doesn't delay the actual answer.

### 3. IndexTTS Integration
**Requirements:**
* Try importing `indextts`. If missing, fall back to `TTS` (Coqui).
* Use GPU acceleration (`cuda`).
* Support "Style Prompts" if available (e.g., "Friendly", "Professional").

### 4. Interface
```python
class TextToSpeech:
    def __init__(self, config): ...
    def speak_stream(self, text_iterator): ...
    def play_filler(self): ...
    def stop(self): ...  # Immediate cut-off (for Barge-In support)
Deliverables
src/voice/tts.py

src/voice/fillers.py

assets/fillers/*.wav (Placeholder generation logic or download script)

tests/test_tts.py

Code snippet

action: create_task
task_id: T005
status: backlog
