# T002: Wake Word & Voice Auth

## Phase 1 | Sprint 1.1-1.2

## Overview
Implement the gating mechanism for ARCHER's always-listening pipeline. The system must continuously monitor audio input but only activate full processing after detecting the wake word "ARCHER" and validating the speaker's identity.

## Technical Requirements

### 1. Wake Word Detection (Sprint 1.1)
**Implementation:** openWakeWord
* Continuous audio monitoring loop (background thread/process)
* Low-latency detection (<300ms from utterance to trigger)
* Wake word: "ARCHER" (customizable model)
* Integration with VAD (Voice Activity Detection) for pre-filtering
* False-positive rate target: <1 per hour of ambient audio

**Deliverables:**
* `src/voice/wake_word.py` - Wake word detection module
* `src/voice/audio_loop.py` - Background audio monitoring loop
* Configuration via `.env`:
  - `WAKE_WORD_MODEL` (path to openWakeWord model)
  - `WAKE_WORD_THRESHOLD` (sensitivity, default 0.5)
  - `AUDIO_DEVICE_INDEX` (mic selection)

### 2. Voice Authentication (Sprint 1.2)
**Implementation:** pyannote.audio OR SpeechBrain speaker verification
* Biometric speaker verification (required for sensitive operations)
* Enrollment flow: Record 3-5 voice samples during initial setup
* Verification flow: Compare incoming speaker embedding vs enrolled profile
* Session policy: Auth token valid until 10s of silence
* Fallback: PIN/password if voice auth fails

**Deliverables:**
* `src/voice/voice_auth.py` - Speaker verification module
* `data/voice_profiles/col_profile.pkl` - Enrolled speaker embeddings
* Configuration via `.env`:
  - `VOICE_AUTH_MODEL` (pyannote or speechbrain model path)
  - `VOICE_AUTH_THRESHOLD` (verification threshold, default 0.7)
  - `VOICE_AUTH_REQUIRED` (bool, enforce for all commands or just sensitive)

### 3. Pipeline Integration
* **State Machine:** IDLE → WAKE_DETECTED → AUTH_PENDING → ACTIVE → IDLE
* **Event Bus:** Pub/Sub for state transitions (wake detected, auth pass/fail, session timeout)
* **VAD Gate:** Pre-filter silence before wake word processing
* **Audio Buffer:** Maintain rolling 2s buffer for capturing full wake phrase

### 4. Safety & Robustness
* Graceful degradation: If wake word model fails to load, enter debug mode with keyboard fallback
* HALT failsafe: "ARCHER HALT" must bypass normal wake word and trigger immediate stop
* Privacy: No audio recording/storage except during active sessions (with user consent)
* Error logging: All detection failures logged to `logs/wake_word_errors.log`

## Success Criteria
1. Wake word detection: >95% accuracy in quiet environment, >85% with ambient noise
2. Voice auth: <3% false accept rate, <5% false reject rate (enrolled speaker)
3. Latency: Wake-to-activation <500ms end-to-end
4. Stability: 24hr continuous operation without crashes
5. HALT command: Responds within 150ms

## Dependencies
* Python 3.10+
* CUDA-enabled PyTorch (for GPU acceleration)
* openWakeWord library
* pyannote.audio OR SpeechBrain
* sounddevice (audio I/O)
* numpy, scipy

## Testing Requirements
* Unit tests for wake word detection (mock audio input)
* Integration test: full pipeline (wake → auth → activation)
* Stress test: 1000 wake word attempts with noise injection
* Negative test: rejection of non-enrolled speakers

## Out of Scope (Future Sprints)
* STT integration (Sprint 1.3+)
* TTS playback (Sprint 1.3)
* Multi-user profiles (Phase 2)

---

```archer-control
action: create_task
task_id: T002
status: backlog
```