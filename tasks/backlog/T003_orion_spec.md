# T003: Voice Authentication

## Phase 1 | Sprint 1.2

## Overview
Implement biometric speaker verification using SpeechBrain to authenticate users based on voice embeddings. This module provides the security layer for ARCHER, ensuring only enrolled speakers can access sensitive operations.

## Technical Requirements

### 1. VoiceAuthenticator Class
**Location:** `src/voice/voice_auth.py`

**Core Responsibilities:**
* Load SpeechBrain speaker embedding model
* Enroll new users by capturing and storing voice embeddings
* Verify incoming speakers against enrolled profiles
* Manage session tokens (valid until 10s silence)

**Class Interface:**
```python
class VoiceAuthenticator:
    def __init__(self, model_name: str, profiles_dir: str)
    def enroll_user(self, user_id: str, audio_samples: list) -> bool
    def verify_speaker(self, audio_chunk, user_id: str, threshold: float = 0.75) -> bool
    def list_enrolled_users(self) -> list
    def delete_user(self, user_id: str) -> bool
```

### 2. Enrollment Flow
**Function:** `enroll_user(user_id, audio_samples)`

**Requirements:**
* Accept exactly 3 audio samples (numpy arrays, 16kHz, mono)
* Generate speaker embedding for each sample using SpeechBrain
* Average the 3 embeddings to create a robust user profile
* Serialize profile as pickle: `data/voice_profiles/{user_id}_profile.pkl`

### 3. Verification Flow
**Function:** `verify_speaker(audio_chunk, user_id)`

**Requirements:**
* Load enrolled profile from `data/voice_profiles/{user_id}_profile.pkl`
* Extract embedding from incoming audio chunk
* Compute cosine similarity between incoming embedding and stored profile
* Return `True` if similarity >= threshold (default 0.75), else `False`

### 4. SpeechBrain Integration
**Model:** `speechbrain/spkrec-ecapa-voxceleb` (ECAPA-TDNN)

**CRITICAL - Import Handling:**
* Use `from speechbrain.inference.speaker import EncoderClassifier`
* **DO NOT** use the deprecated `pretrained` module.

### 5. Data Management
**Directory:** `data/voice_profiles/`
**Serialization:** `pickle`

### 6. Session Management
**Requirements:**
* After successful verification, issue session token valid for 10s of silence
* Track last voice activity timestamp
* Auto-expire session if silence exceeds threshold

### 7. Security & Privacy
* **No Raw Audio Storage:** Only embeddings are saved.
* **Threshold Tuning:** Target FAR <3%.
* **Logging:** Log all auth attempts to `logs/voice_auth.log`.

## Deliverables
1. `src/voice/voice_auth.py` - Core Class
2. `tests/test_voice_auth.py` - Unit Tests
3. `scripts/enroll_voice.py` - CLI Tool for enrollment

```archer-control
action: create_task
task_id: T003
status: backlog
```