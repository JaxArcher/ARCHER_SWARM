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
    def enroll_user(self, user_id: str, audio_samples: List[np.ndarray]) -> bool
    def verify_speaker(self, audio_chunk: np.ndarray, user_id: str, threshold: float = 0.75) -> bool
    def get_embedding(self, audio: np.ndarray) -> np.ndarray
    def list_enrolled_users(self) -> List[str]
    def delete_user(self, user_id: str) -> bool
```

### 2. Enrollment Flow
**Function:** `enroll_user(user_id, audio_samples)`

**Requirements:**
* Accept exactly 3 audio samples (numpy arrays, 16kHz, mono)
* Generate speaker embedding for each sample using SpeechBrain
* Average the 3 embeddings to create a robust user profile
* Serialize profile as pickle: `data/voice_profiles/{user_id}_profile.pkl`
* Profile structure:
  ```python
  {
      "user_id": str,
      "embedding": np.ndarray,  # averaged from 3 samples
      "enrolled_at": str,       # ISO timestamp
      "sample_count": int       # always 3
  }
  ```

**Validation:**
* Each audio sample must be 2-5 seconds in duration
* SNR (signal-to-noise ratio) check: reject samples with <10dB SNR
* Return `True` on success, `False` if enrollment fails

### 3. Verification Flow
**Function:** `verify_speaker(audio_chunk, user_id)`

**Requirements:**
* Load enrolled profile from `data/voice_profiles/{user_id}_profile.pkl`
* Extract embedding from incoming audio chunk
* Compute cosine similarity between incoming embedding and stored profile
* Return `True` if similarity ≥ threshold (default 0.75), else `False`

**Edge Cases:**
* If user_id not found → return `False`
* If audio is too short (<1s) → return `False`
* If embedding extraction fails → log error, return `False`

### 4. SpeechBrain Integration
**Model:** `speechbrain/spkrec-ecapa-voxceleb` (ECAPA-TDNN)

**CRITICAL - Import Handling:**
* Use the **modern** SpeechBrain API to avoid deprecation errors:
  ```python
  from speechbrain.inference.speaker import EncoderClassifier

  # Correct usage:
  classifier = EncoderClassifier.from_hparams(
      source="speechbrain/spkrec-ecapa-voxceleb",
      savedir="models/speaker_verification"
  )

  # DO NOT use deprecated pretrained.EncoderClassifier
  ```

**Configuration via `.env`:**
* `VOICE_AUTH_MODEL` - model identifier (default: `speechbrain/spkrec-ecapa-voxceleb`)
* `VOICE_AUTH_THRESHOLD` - cosine similarity threshold (default: `0.75`)
* `VOICE_AUTH_REQUIRED` - enforce auth for all commands or just sensitive (default: `sensitive`)
* `VOICE_PROFILES_DIR` - path to profiles directory (default: `data/voice_profiles`)

### 5. Data Management
**Directory Structure:**
```
data/
└── voice_profiles/
    ├── col_profile.pkl
    ├── user2_profile.pkl
    └── ...
```

**Serialization:**
* Use `pickle` for profile storage (fast, simple)
* Include version number for future migration: `profile_version: 1`

### 6. Session Management
**Requirements:**
* After successful verification, issue session token valid for 10s of silence
* Track last voice activity timestamp
* Auto-expire session if silence exceeds threshold
* Session state stored in-memory (not persistent across restarts)

### 7. Security & Privacy
* **No Raw Audio Storage:** Only embeddings are saved
* **Threshold Tuning:** False Accept Rate (FAR) target <3%, False Reject Rate (FRR) target <5%
* **Logging:** Log all auth attempts (success/fail) to `logs/voice_auth.log` with timestamps
* **Fallback:** If voice auth fails 3 times consecutively, prompt for PIN/password

### 8. Error Handling
* Graceful degradation if model fails to load (log error, disable auth requirement)
* Handle corrupted profile files (delete and prompt re-enrollment)
* Network errors during model download (retry with exponential backoff)

## Deliverables
1. `src/voice/voice_auth.py` - VoiceAuthenticator class implementation
2. `data/voice_profiles/` - Directory for storing profiles (initially empty)
3. `tests/test_voice_auth.py` - Unit tests
4. `scripts/enroll_voice.py` - CLI tool for enrolling users during setup
5. Updated `.env.example` with voice auth configuration

## Success Criteria
1. **Accuracy:** FAR <3%, FRR <5% on enrolled speaker
2. **Latency:** Verification completes in <200ms
3. **Robustness:** Handles background noise (SNR down to 10dB)
4. **Reliability:** No crashes during 100 consecutive auth attempts

## Testing Requirements
* **Unit Tests:**
  - Test enrollment with 3 valid samples
  - Test verification success (enrolled speaker)
  - Test verification failure (different speaker)
  - Test edge cases (missing profile, corrupted pickle)
* **Integration Tests:**
  - End-to-end: enroll → verify → session expiry
  - Stress test: 1000 verifications with varying noise levels

## Dependencies
* `speechbrain` (≥0.5.16)
* `torch` (CUDA-enabled for GPU acceleration)
* `numpy`, `scipy`
* `soundfile` (audio I/O)
* `pickle` (standard library)

## Out of Scope (Future Sprints)
* Multi-user profiles (Phase 2)
* Anti-spoofing detection (Phase 3)
* Continuous authentication (Phase 3)

---

```archer-control
action: create_task
task_id: T003
status: backlog
```