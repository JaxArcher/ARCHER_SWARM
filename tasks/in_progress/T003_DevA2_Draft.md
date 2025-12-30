As Dev-A2, my focus is on a low-latency, functional, and performant implementation. I will use `numpy` for audio data, `torch` for efficient GPU computation, and direct file I/O with `pickle`. Caching will be used to minimize disk reads during verification.

Here are the deliverables for Task T003.

---

### 1. Core Class: `src/voice/voice_auth.py`

This file contains the `VoiceAuthenticator` class. It's optimized to load the model once, cache user profiles in memory, and perform all computations on the GPU if available. The session management is designed for fast, repeated checks.

```python
# src/voice/voice_auth.py

import logging
import pickle
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

# Suppress HuggingFace informational messages
from transformers import logging as hf_logging
hf_logging.set_verbosity_error()

# Deferred import for performance
try:
    from speechbrain.inference.speaker import EncoderClassifier
except ImportError:
    EncoderClassifier = None

# Configure logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] - %(message)s",
    handlers=[
        logging.FileHandler(log_dir / "voice_auth.log"),
        logging.StreamHandler(),
    ],
)


class VoiceAuthenticator:
    """
    Handles biometric speaker verification using pre-trained embedding models.

    This class is optimized for low-latency verification by:
    - Loading the model onto the GPU (if available) only once.
    - Caching recently used user profiles in memory to avoid disk I/O.
    - Using batched, vectorized operations for all embedding and similarity calculations.
    """

    def __init__(
        self,
        model_name: str = "speechbrain/spkrec-ecapa-voxceleb",
        profiles_dir: str = "data/voice_profiles",
        device: str | None = None,
    ):
        """
        Initializes the authenticator and loads the ML model.

        Args:
            model_name (str): The SpeechBrain model to use.
            profiles_dir (str): Directory to store serialized user embeddings.
            device (str, optional): The torch device ('cuda', 'cpu'). Auto-detects if None.
        """
        if EncoderClassifier is None:
            raise ImportError(
                "SpeechBrain not found. Please install with: pip install speechbrain"
            )

        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(parents=True, exist_ok=True)

        self.device = torch.device(
            device or ("cuda" if torch.cuda.is_available() else "cpu")
        )
        logging.info(f"VoiceAuthenticator using device: {self.device}")

        # This will download and cache the model on first run
        model_cache_dir = Path("models") / model_name.replace("/", "_")
        self.classifier = EncoderClassifier.from_hparams(
            source=model_name,
            savedir=model_cache_dir,
            run_opts={"device": self.device},
        )
        logging.info(f"Loaded speaker verification model: {model_name}")

        # Session state
        self.session_user_id: str | None = None
        self.session_expiry: float = 0.0
        self.session_duration: float = 10.0  # 10 seconds of inactivity

    @lru_cache(maxsize=32)
    def _load_profile(self, user_id: str) -> torch.Tensor | None:
        """Loads a user's embedding profile from disk with LRU caching."""
        profile_path = self.profiles_dir / f"{user_id}_profile.pkl"
        if not profile_path.exists():
            return None
        try:
            with open(profile_path, "rb") as f:
                # Load numpy array and convert to tensor on the correct device
                embedding = pickle.load(f)
                return torch.from_numpy(embedding).to(self.device)
        except (pickle.UnpicklingError, EOFError) as e:
            logging.error(f"Failed to load profile for {user_id}: {e}")
            return None

    def _get_embedding(self, audio_chunk: np.ndarray) -> torch.Tensor:
        """Generates a speaker embedding from a raw audio chunk."""
        # Ensure audio is float32 and mono
        if audio_chunk.dtype != np.float32:
            audio_chunk = audio_chunk.astype(np.float32)

        audio_tensor = torch.from_numpy(audio_chunk).to(self.device)
        # Add batch and channel dimensions if necessary
        if audio_tensor.ndim == 1:
            audio_tensor = audio_tensor.unsqueeze(0)

        with torch.no_grad():
            embedding = self.classifier.encode_batch(audio_tensor)
            embedding = embedding.squeeze() # Remove batch/channel dims
        return embedding

    def enroll_user(self, user_id: str, audio_samples: list[np.ndarray]) -> bool:
        """
        Enrolls a new user by creating and storing an averaged voice embedding.

        Args:
            user_id (str): The unique identifier for the user.
            audio_samples (list): A list of exactly 3 numpy arrays (16kHz, mono, float32).

        Returns:
            bool: True if enrollment was successful, False otherwise.
        """
        if len(audio_samples) != 3:
            logging.error(f"Enrollment for {user_id} failed: Expected 3 audio samples, got {len(audio_samples)}")
            return False

        try:
            tensors = [torch.from_numpy(sample.astype(np.float32)).to(self.device) for sample in audio_samples]
            with torch.no_grad():
                # Process all samples in one batch for efficiency
                embeddings = self.classifier.encode_batch(torch.stack(tensors))

            # Average embeddings to create a robust profile
            profile_embedding = torch.mean(embeddings, dim=0, keepdim=True).squeeze()

            # Save profile as a numpy array using pickle
            profile_path = self.profiles_dir / f"{user_id}_profile.pkl"
            with open(profile_path, "wb") as f:
                # Store on CPU as numpy array for portability
                pickle.dump(profile_embedding.cpu().numpy(), f)

            logging.info(f"Successfully enrolled user: {user_id}")
            # Clear cache in case this user was checked before enrolling
            self._load_profile.cache_clear()
            return True

        except Exception as e:
            logging.error(f"An error occurred during enrollment for {user_id}: {e}")
            return False

    def verify_speaker(
        self, audio_chunk: np.ndarray, user_id: str, threshold: float = 0.80
    ) -> bool:
        """
        Verifies an audio chunk against an enrolled user's profile.
        On success, a session is created/refreshed.

        Args:
            audio_chunk (np.ndarray): The incoming audio to verify.
            user_id (str): The claimed identity of the speaker.
            threshold (float): The cosine similarity threshold for a match.

        Returns:
            bool: True if the speaker is verified, False otherwise.
        """
        profile_embedding = self_load_profile(user_id)
        if profile_embedding is None:
            logging.warning(f"Verification failed: No profile found for user {user_id}")
            return False

        incoming_embedding = self._get_embedding(audio_chunk)

        # Compute cosine similarity on the GPU
        similarity = F.cosine_similarity(
            profile_embedding.unsqueeze(0), incoming_embedding.unsqueeze(0)
        ).item()

        is_verified = similarity >= threshold
        
        log_level = logging.INFO if is_verified else logging.WARNING
        logging.log(
            log_level,
            f"Verification attempt for '{user_id}': "
            f"Similarity={similarity:.4f} | Threshold={threshold} | Result={'PASS' if is_verified else 'FAIL'}"
        )

        if is_verified:
            self.start_or_refresh_session(user_id)
            
        return is_verified

    def start_or_refresh_session(self, user_id: str):
        """Starts a new session or refreshes an existing one."""
        logging.info(f"Session started/refreshed for user: {user_id}")
        self.session_user_id = user_id
        self.session_expiry = time.time() + self.session_duration
        
    def is_session_valid(self, user_id: str) -> bool:
        """Checks if a user has a valid, unexpired session."""
        if self.session_user_id == user_id and time.time() < self.session_expiry:
            return True
        return False
        
    def end_session(self):
        """Explicitly ends the current session."""
        if self.session_user_id:
            logging.info(f"Session ended for user: {self.session_user_id}")
            self.session_user_id = None
            self.session_expiry = 0.0

    def list_enrolled_users(self) -> list[str]:
        """Returns a list of all enrolled user IDs."""
        return [p.stem.replace("_profile", "") for p in self.profiles_dir.glob("*.pkl")]

    def delete_user(self, user_id: str) -> bool:
        """Deletes a user's voice profile."""
        profile_path = self.profiles_dir / f"{user_id}_profile.pkl"
        if profile_path.exists():
            profile_path.unlink()
            self._load_profile.cache_clear()  # Ensure cache is invalidated
            logging.info(f"Deleted profile for user: {user_id}")
            return True
        logging.warning(f"Attempted to delete non-existent user: {user_id}")
        return False

```

---

### 2. CLI Enrollment Tool: `scripts/enroll_voice.py`

This script provides a user-friendly way to enroll new speakers. It uses `sounddevice` for cross-platform audio recording and directly interfaces with the `VoiceAuthenticator`.

```python
# scripts/enroll_voice.py

import argparse
import sys
import time

import numpy as np
import sounddevice as sd

# Add project root to path to allow direct script execution
sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.voice.voice_auth import VoiceAuthenticator

# Constants
SAMPLERATE = 16000
CHANNELS = 1
DURATION = 4  # seconds per sample

def record_sample(samplerate: int, duration: int) -> np.ndarray:
    """Records a single audio sample from the default microphone."""
    print(f"Recording for {duration} seconds...")
    audio_data = sd.rec(
        int(duration * samplerate), samplerate=samplerate, channels=CHANNELS, dtype="float32"
    )
    sd.wait()  # Wait for recording to complete
    print("Recording complete.")
    return audio_data.flatten()

def main():
    """Main function to handle CLI enrollment process."""
    parser = argparse.ArgumentParser(description="Enroll a new user for voice authentication.")
    parser.add_argument("user_id", type=str, help="The unique identifier for the user (e.g., 'col').")
    args = parser.parse_args()
    user_id = args.user_id

    print(f"--- Voice Enrollment for user: '{user_id}' ---")
    
    authenticator = VoiceAuthenticator()
    
    if user_id in authenticator.list_enrolled_users():
        overwrite = input(f"User '{user_id}' already exists. Overwrite? (y/N): ").lower()
        if overwrite != 'y':
            print("Enrollment cancelled.")
            return

    print("\nYou will be asked to provide 3 voice samples.")
    print("Please say a consistent phrase, like 'The quick brown fox jumps over the lazy dog'.\n")

    audio_samples = []
    for i in range(3):
        input(f"Press Enter to start recording sample #{i+1}...")
        time.sleep(0.5) # Small pause
        sample = record_sample(SAMPLERATE, DURATION)
        audio_samples.append(sample)
        print("-" * 20)

    print("Processing samples and creating voice profile...")
    success = authenticator.enroll_user(user_id, audio_samples)

    if success:
        print(f"\n✅ Enrollment successful for user '{user_id}'.")
    else:
        print(f"\n❌ Enrollment failed. Please check the logs and try again.")

if __name__ == "__main__":
    main()
```

---

### 3. Unit Tests: `tests/test_voice_auth.py`

These tests use `pytest` and mocking to validate the logic of `VoiceAuthenticator` without needing a live model or microphone. This ensures fast, reliable, and isolated testing.

```python
# tests/test_voice_auth.py

import pickle
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
import torch

# This import assumes the test is run from the project root (e.g., `pytest`)
from src.voice.voice_auth import VoiceAuthenticator

@pytest.fixture
def mock_classifier():
    """Fixture to mock the SpeechBrain EncoderClassifier."""
    mock = MagicMock()
    # Mock encode_batch to return predictable embeddings
    def mock_encode(tensors):
        # Return a unique tensor for each input based on its sum
        return torch.stack([torch.full((1, 192), t.sum().item()) for t in tensors])
    mock.encode_batch = mock_encode
    return mock

@pytest.fixture
def temp_profiles_dir(tmp_path):
    """Create a temporary directory for voice profiles."""
    return tmp_path / "profiles"

@patch("src.voice.voice_auth.EncoderClassifier")
def test_authenticator_init(MockEncoder, temp_profiles_dir):
    """Test that the class initializes correctly."""
    MockEncoder.from_hparams.return_value = mock_classifier()
    auth = VoiceAuthenticator(profiles_dir=str(temp_profiles_dir))
    assert auth.device is not None
    assert temp_profiles_dir.exists()
    MockEncoder.from_hparams.assert_called_once()

@patch("src.voice.voice_auth.EncoderClassifier")
def test_enroll_user(MockEncoder, temp_profiles_dir):
    """Test the user enrollment process."""
    MockEncoder.from_hparams.return_value = mock_classifier()
    auth = VoiceAuthenticator(profiles_dir=str(temp_profiles_dir))
    
    # Create 3 distinct audio samples
    samples = [np.ones(16000, dtype=np.float32) * (i + 1) for i in range(3)]
    user_id = "test_user"
    
    success = auth.enroll_user(user_id, samples)
    assert success
    
    profile_path = temp_profiles_dir / f"{user_id}_profile.pkl"
    assert profile_path.exists()
    
    # Check the content of the profile
    with open(profile_path, "rb") as f:
        embedding = pickle.load(f)
    assert isinstance(embedding, np.ndarray)
    assert embedding.shape == (192,)
    # The averaged embedding should be (1+2+3)/3 = 2 * 16000
    assert np.isclose(embedding.mean(), 32000.0)

@patch("src.voice.voice_auth.EncoderClassifier")
def test_verify_speaker_success_and_fail(MockEncoder, temp_profiles_dir):
    """Test speaker verification logic."""
    classifier = mock_classifier()
    MockEncoder.from_hparams.return_value = classifier
    auth = VoiceAuthenticator(profiles_dir=str(temp_profiles_dir))
    user_id = "test_user"

    # Enroll user
    samples = [np.ones(16000, dtype=np.float32) * (i + 1) for i in range(3)]
    auth.enroll_user(user_id, samples)
    
    # Verification should succeed with a similar sample
    good_sample = np.ones(16000, dtype=np.float32) * 2.0  # Similar to the average
    assert auth.verify_speaker(good_sample, user_id, threshold=0.99) == True
    
    # Verification should fail with a different sample
    bad_sample = np.ones(16000, dtype=np.float32) * 100.0
    assert auth.verify_speaker(bad_sample, user_id, threshold=0.99) == False
    
    # Verification should fail for a non-existent user
    assert auth.verify_speaker(good_sample, "unknown_user") == False

@patch("src.voice.voice_auth.EncoderClassifier")
def test_session_management(MockEncoder, temp_profiles_dir):
    """Test the session start and validation logic."""
    MockEncoder.from_hparams.return_value = mock_classifier()
    auth = VoiceAuthenticator(profiles_dir=str(temp_profiles_dir))
    auth.session_duration = 0.1 # Use a short duration for testing
    user_id = "session_user"
    
    # Enroll user
    samples = [np.ones(16000, dtype=np.float32)] * 3
    auth.enroll_user(user_id, samples)
    
    # Verify to start session
    auth.verify_speaker(samples[0], user_id, threshold=0.99)
    
    # Session should be immediately valid
    assert auth.is_session_valid(user_id) == True
    assert auth.is_session_valid("other_user") == False
    
    # After duration, session should be invalid
    time.sleep(0.15)
    assert auth.is_session_valid(user_id) == False
    
    # Test session end
    auth.start_or_refresh_session(user_id)
    assert auth.is_session_valid(user_id) == True
    auth.end_session()
    assert auth.is_session_valid(user_id) == False

@patch("src.voice.voice_auth.EncoderClassifier")
def test_user_management(MockEncoder, temp_profiles_dir):
    """Test listing and deleting users."""
    MockEncoder.from_hparams.return_value = mock_classifier()
    auth = VoiceAuthenticator(profiles_dir=str(temp_profiles_dir))
    
    samples = [np.zeros(100, dtype=np.float32)] * 3
    auth.enroll_user("user1", samples)
    auth.enroll_user("user2", samples)
    
    users = auth.list_enrolled_users()
    assert sorted(users) == ["user1", "user2"]
    
    # Delete a user
    assert auth.delete_user("user1") == True
    assert sorted(auth.list_enrolled_users()) == ["user2"]
    
    # Deleting non-existent user should fail
    assert auth.delete_user("user1") == False
```