As Dev-A1, I have analyzed the requirements for task `T003: Voice Authentication`. My implementation focuses on creating a modular, robust, and secure `VoiceAuthenticator` class, adhering to the project's high standards for defensive programming and clear architecture.

Here are the deliverables for this task.

---

### 1. Core Class: `src/voice/voice_auth.py`

This file contains the primary `VoiceAuthenticator` class. It encapsulates all logic related to model loading, user enrollment, verification, and session management. I've designed it to be self-contained and easily integrated into the main application loop. Defensive checks are included for inputs, file operations, and session state.

```python
# src/voice/voice_auth.py

"""
Voice Authentication Module for ARCHER.

This module provides the VoiceAuthenticator class, which uses SpeechBrain's
ECAPA-TDNN model to perform speaker verification. It handles user enrollment,
verification, and session management based on voice biometrics.
"""

import logging
import pickle
import time
from pathlib import Path
from typing import List, Dict, Optional, Any

import numpy as np
import torch
import torchaudio

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Attempt to import SpeechBrain, with clear instructions if it fails.
try:
    from speechbrain.inference.speaker import EncoderClassifier
except ImportError:
    logger.error("SpeechBrain not found. Please install it with: pip install speechbrain")
    raise

# --- Constants ---
DEFAULT_MODEL_SOURCE = "speechbrain/spkrec-ecapa-voxceleb"
DEFAULT_PROFILES_DIR = "data/voice_profiles"
EXPECTED_SAMPLE_RATE = 16000
NUM_ENROLLMENT_SAMPLES = 3
DEFAULT_SESSION_DURATION_S = 10.0 # Session expires after 10s of silence

# --- Custom Exceptions ---
class VoiceAuthError(Exception):
    """Base exception for voice authentication errors."""
    pass

class EnrollmentError(VoiceAuthError):
    """Exception raised for errors during the enrollment process."""
    pass

class VerificationError(VoiceAuthError):
    """Exception raised for errors during the verification process."""
    pass

class ProfileNotFoundError(VoiceAuthError):
    """Exception raised when a user profile cannot be found."""
    pass


class VoiceAuthenticator:
    """
    Manages speaker enrollment, verification, and authentication sessions.

    This class provides a high-level interface to a speaker recognition model,
    handling the storage of voice profiles and managing a short-lived,
    time-based authentication session.
    """

    def __init__(
        self,
        model_source: str = DEFAULT_MODEL_SOURCE,
        profiles_dir: str = DEFAULT_PROFILES_DIR,
        device: Optional[str] = None
    ):
        """
        Initializes the VoiceAuthenticator.

        Args:
            model_source (str): The HuggingFace model identifier for the speaker embedding model.
            profiles_dir (str): The directory to store user voice profiles.
            device (Optional[str]): The device to run the model on (e.g., "cuda", "cpu").
                                    If None, it will be auto-detected.
        """
        self.profiles_dir = Path(profiles_dir)
        self.device = device if device else self._auto_select_device()
        self.session_duration = DEFAULT_SESSION_DURATION_S

        self._similarity = torch.nn.CosineSimilarity(dim=-1, eps=1e-6)
        self._current_session: Dict[str, Any] = {'user_id': None, 'expires_at': 0.0}

        try:
            logger.info(f"Loading speaker verification model '{model_source}' onto device '{self.device}'...")
            self.classifier = EncoderClassifier.from_hparams(
                source=model_source,
                run_opts={"device": self.device}
            )
            logger.info("Model loaded successfully.")
        except Exception as e:
            logger.critical(f"Failed to load SpeechBrain model: {e}", exc_info=True)
            raise VoiceAuthError(f"Could not initialize SpeechBrain model: {e}")

        # Defensive measure: Ensure the profiles directory exists.
        try:
            self.profiles_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            logger.critical(f"Failed to create profiles directory at {self.profiles_dir}: {e}")
            raise VoiceAuthError(f"Could not create profiles directory: {e}")

    def _auto_select_device(self) -> str:
        """Selects CUDA if available, otherwise CPU."""
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Auto-selected device: {dev}")
        return dev

    def enroll_user(self, user_id: str, audio_samples: List[np.ndarray]) -> bool:
        """
        Enrolls a new user by creating a voice profile from audio samples.

        Args:
            user_id (str): A unique identifier for the user.
            audio_samples (List[np.ndarray]): A list of exactly 3 raw audio samples
                                             as NumPy arrays (16kHz, mono).

        Returns:
            bool: True if enrollment was successful, False otherwise.

        Raises:
            EnrollmentError: If input validation fails or profile cannot be saved.
        """
        logger.info(f"Starting enrollment process for user_id: '{user_id}'")

        # --- Defensive Input Validation ---
        if not user_id or not isinstance(user_id, str):
            raise EnrollmentError("User ID must be a non-empty string.")

        if len(audio_samples) != NUM_ENROLLMENT_SAMPLES:
            raise EnrollmentError(
                f"Enrollment requires exactly {NUM_ENROLLMENT_SAMPLES} audio samples, "
                f"but {len(audio_samples)} were provided."
            )

        profile_path = self.profiles_dir / f"{user_id}_profile.pkl"
        if profile_path.exists():
            logger.warning(f"Profile for user '{user_id}' already exists. Overwriting.")

        try:
            embeddings = []
            for i, sample in enumerate(audio_samples):
                if not isinstance(sample, np.ndarray):
                    raise EnrollmentError(f"Audio sample {i+1} is not a NumPy array.")
                
                # Convert to Torch tensor and add batch dimension
                audio_tensor = torch.tensor(sample).unsqueeze(0).to(self.device)
                embedding = self.classifier.encode_batch(audio_tensor)
                embeddings.append(embedding)

            # Average the embeddings to create a robust profile
            stacked_embeddings = torch.cat(embeddings, dim=0)
            averaged_embedding = torch.mean(stacked_embeddings, dim=0, keepdim=True)
            
            # Squeeze to remove batch and channel dims, then move to CPU for pickling
            profile_embedding = averaged_embedding.squeeze().cpu().numpy()

            # Serialize and save the profile
            with open(profile_path, 'wb') as f:
                pickle.dump(profile_embedding, f)

            logger.info(f"Successfully enrolled user '{user_id}' and saved profile to {profile_path}")
            return True

        except Exception as e:
            logger.error(f"An error occurred during enrollment for user '{user_id}': {e}", exc_info=True)
            # Cleanup partially created file
            if profile_path.exists():
                profile_path.unlink()
            return False

    def _load_profile(self, user_id: str) -> Optional[np.ndarray]:
        """Loads a user's voice profile embedding from disk."""
        profile_path = self.profiles_dir / f"{user_id}_profile.pkl"
        if not profile_path.exists():
            return None
        try:
            with open(profile_path, 'rb') as f:
                return pickle.load(f)
        except (pickle.UnpicklingError, EOFError, FileNotFoundError) as e:
            logger.error(f"Failed to load or unpickle profile for '{user_id}': {e}")
            return None

    def verify_speaker(
        self,
        audio_chunk: np.ndarray,
        user_id: str,
        threshold: float = 0.75
    ) -> bool:
        """
        Verifies an audio chunk against an enrolled user's voice profile.

        If verification is successful, a new authentication session is started.

        Args:
            audio_chunk (np.ndarray): The incoming audio to verify (16kHz, mono).
            user_id (str): The user ID to verify against.
            threshold (float): The cosine similarity threshold for a match (0.0 to 1.0).

        Returns:
            bool: True if the speaker is verified, False otherwise.
        
        Raises:
            VerificationError: If input validation fails.
            ProfileNotFoundError: If the specified user profile does not exist.
        """
        if not (0.0 < threshold <= 1.0):
             raise VerificationError("Threshold must be between 0.0 and 1.0.")

        profile_embedding_np = self._load_profile(user_id)
        if profile_embedding_np is None:
            raise ProfileNotFoundError(f"No profile found for user_id '{user_id}'.")

        try:
            # Prepare tensors for comparison
            profile_tensor = torch.tensor(profile_embedding_np).unsqueeze(0).to(self.device)
            audio_tensor = torch.tensor(audio_chunk).unsqueeze(0).to(self.device)

            # Generate embedding for the incoming audio
            test_embedding = self.classifier.encode_batch(audio_tensor)

            # Calculate similarity
            score = self._similarity(profile_tensor, test_embedding).item()
            is_verified = score >= threshold

            log_msg = (
                f"Verification attempt for user '{user_id}': "
                f"Score={score:.4f}, Threshold={threshold}, "
                f"Result={'SUCCESS' if is_verified else 'FAILURE'}"
            )
            logger.info(log_msg)

            if is_verified:
                self._start_session(user_id)

            return is_verified

        except Exception as e:
            logger.error(f"An error occurred during verification for '{user_id}': {e}", exc_info=True)
            return False

    def _start_session(self, user_id: str):
        """Starts a new authentication session for the given user."""
        logger.info(f"Starting new auth session for user '{user_id}'.")
        self._current_session['user_id'] = user_id
        self._current_session['expires_at'] = time.time() + self.session_duration

    def refresh_session(self):
        """Refreshes the current session timer if a session is active."""
        if self._current_session['user_id'] is not None:
            self._current_session['expires_at'] = time.time() + self.session_duration
            logger.debug(f"Auth session for '{self._current_session['user_id']}' refreshed.")
            
    def end_session(self):
        """Immediately invalidates the current authentication session."""
        if self._current_session['user_id']:
            logger.info(f"Auth session for '{self._current_session['user_id']}' ended.")
            self._current_session = {'user_id': None, 'expires_at': 0.0}

    def get_authenticated_user(self) -> Optional[str]:
        """
        Checks if there is a valid, non-expired session.

        Returns:
            Optional[str]: The user_id of the authenticated user, or None if the
                           session is invalid or expired.
        """
        session = self._current_session
        if session['user_id'] and time.time() < session['expires_at']:
            return session['user_id']
        
        # Invalidate session if it has expired
        if session['user_id'] and time.time() >= session['expires_at']:
            logger.info(f"Auth session for '{session['user_id']}' has expired.")
            self.end_session()
            
        return None

    def list_enrolled_users(self) -> List[str]:
        """Returns a list of all user IDs with enrolled profiles."""
        if not self.profiles_dir.exists():
            return []
        
        return [p.stem.replace('_profile', '') for p in self.profiles_dir.glob('*_profile.pkl')]

    def delete_user(self, user_id: str) -> bool:
        """
        Deletes a user's voice profile.

        Args:
            user_id (str): The ID of the user to delete.

        Returns:
            bool: True if deletion was successful, False if the profile did not exist.
        """
        profile_path = self.profiles_dir / f"{user_id}_profile.pkl"
        if profile_path.exists():
            try:
                profile_path.unlink()
                logger.info(f"Deleted profile for user '{user_id}'.")
                # If the deleted user has an active session, end it.
                if self._current_session['user_id'] == user_id:
                    self.end_session()
                return True
            except OSError as e:
                logger.error(f"Error deleting profile file for '{user_id}': {e}")
                return False
        else:
            logger.warning(f"Attempted to delete non-existent profile for user '{user_id}'.")
            return False

```
---
### 2. Unit Tests: `tests/test_voice_auth.py`

This test suite ensures the reliability of the `VoiceAuthenticator`. It uses `pytest` and its `tmp_path` fixture to create an isolated environment for testing file operations. Mock audio data is generated to test enrollment, verification, and session logic without requiring real hardware.

```python
# tests/test_voice_auth.py

"""
Unit tests for the VoiceAuthenticator class.

These tests use pytest fixtures to create a temporary directory for voice
profiles and generate mock audio data to simulate real-world usage.
"""

import time
import pytest
import numpy as np
from pathlib import Path

# Adjust path to import from src
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.voice.voice_auth import (
    VoiceAuthenticator,
    EnrollmentError,
    ProfileNotFoundError,
    NUM_ENROLLMENT_SAMPLES
)

# --- Test Constants ---
TEST_USER = "col"
SAMPLE_RATE = 16000
AUDIO_DURATION_S = 3

@pytest.fixture(scope="module")
def mock_audio_samples():
    """Generates a list of realistic mock audio samples."""
    # Create distinct samples for more realistic testing
    return [
        (np.sin(np.linspace(0, 440 * 2 * np.pi * AUDIO_DURATION_S, SAMPLE_RATE * AUDIO_DURATION_S)) * 0.5).astype(np.float32),
        (np.sin(np.linspace(0, 550 * 2 * np.pi * AUDIO_DURATION_S, SAMPLE_RATE * AUDIO_DURATION_S)) * 0.5).astype(np.float32),
        (np.sin(np.linspace(0, 660 * 2 * np.pi * AUDIO_DURATION_S, SAMPLE_RATE * AUDIO_DURATION_S)) * 0.5).astype(np.float32)
    ]

@pytest.fixture
def authenticator(tmp_path):
    """Provides a VoiceAuthenticator instance with a temporary profiles directory."""
    # Using 'cpu' for tests to avoid GPU dependency in CI/CD environments
    return VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")


class TestVoiceAuthenticator:

    def test_initialization(self, authenticator, tmp_path):
        assert authenticator.profiles_dir == tmp_path
        assert tmp_path.exists()
        assert authenticator.classifier is not None

    def test_enrollment_success(self, authenticator, mock_audio_samples):
        success = authenticator.enroll_user(TEST_USER, mock_audio_samples)
        assert success
        assert (authenticator.profiles_dir / f"{TEST_USER}_profile.pkl").exists()

    def test_enrollment_failure_wrong_sample_count(self, authenticator, mock_audio_samples):
        with pytest.raises(EnrollmentError):
            authenticator.enroll_user(TEST_USER, mock_audio_samples[:2]) # Too few
        with pytest.raises(EnrollmentError):
            authenticator.enroll_user(TEST_USER, mock_audio_samples * 2) # Too many

    def test_enrollment_failure_bad_userid(self, authenticator, mock_audio_samples):
        with pytest.raises(EnrollmentError):
            authenticator.enroll_user("", mock_audio_samples)

    def test_list_enrolled_users(self, authenticator, mock_audio_samples):
        assert authenticator.list_enrolled_users() == []
        authenticator.enroll_user("user1", mock_audio_samples)
        authenticator.enroll_user("user2", mock_audio_samples)
        users = sorted(authenticator.list_enrolled_users())
        assert users == ["user1", "user2"]

    def test_delete_user(self, authenticator, mock_audio_samples):
        authenticator.enroll_user(TEST_USER, mock_audio_samples)
        assert TEST_USER in authenticator.list_enrolled_users()
        
        success = authenticator.delete_user(TEST_USER)
        assert success
        assert TEST_USER not in authenticator.list_enrolled_users()
        assert not (authenticator.profiles_dir / f"{TEST_USER}_profile.pkl").exists()
        
        # Test deleting a non-existent user
        fail = authenticator.delete_user("non_existent_user")
        assert not fail

    def test_verification_success_high_similarity(self, authenticator, mock_audio_samples):
        authenticator.enroll_user(TEST_USER, mock_audio_samples)
        # Verifying with one of the enrollment samples should yield a very high score
        is_verified = authenticator.verify_speaker(mock_audio_samples[0], TEST_USER, threshold=0.85)
        assert is_verified

    def test_verification_failure_low_similarity(self, authenticator, mock_audio_samples):
        authenticator.enroll_user(TEST_USER, mock_audio_samples)
        # Create dissimilar audio (noise)
        noise_sample = np.random.randn(SAMPLE_RATE * AUDIO_DURATION_S).astype(np.float32)
        is_verified = authenticator.verify_speaker(noise_sample, TEST_USER, threshold=0.75)
        assert not is_verified
        
    def test_verification_failure_user_not_found(self, authenticator, mock_audio_samples):
        with pytest.raises(ProfileNotFoundError):
            authenticator.verify_speaker(mock_audio_samples[0], "unknown_user")

    def test_session_management_flow(self, authenticator, mock_audio_samples):
        authenticator.session_duration = 0.1 # Use a short duration for testing
        authenticator.enroll_user(TEST_USER, mock_audio_samples)

        # 1. No session initially
        assert authenticator.get_authenticated_user() is None
        
        # 2. Verification fails, no session
        noise_sample = np.random.randn(SAMPLE_RATE * AUDIO_DURATION_S).astype(np.float32)
        authenticator.verify_speaker(noise_sample, TEST_USER)
        assert authenticator.get_authenticated_user() is None

        # 3. Verification succeeds, session starts
        authenticator.verify_speaker(mock_audio_samples[0], TEST_USER)
        assert authenticator.get_authenticated_user() == TEST_USER

        # 4. Session expires after duration
        time.sleep(0.2)
        assert authenticator.get_authenticated_user() is None

        # 5. Test session refresh
        authenticator.verify_speaker(mock_audio_samples[1], TEST_USER)
        assert authenticator.get_authenticated_user() == TEST_USER
        time.sleep(0.05)
        authenticator.refresh_session() # Keep it alive
        time.sleep(0.06)
        assert authenticator.get_authenticated_user() == TEST_USER # Should still be valid

        # 6. Test explicit session end
        authenticator.end_session()
        assert authenticator.get_authenticated_user() is None
```

---
### 3. CLI Tool: `scripts/enroll_voice.py`

This script provides a user-friendly command-line interface for managing voice profiles. It allows the project owner, Col, to easily enroll, list, and delete users without writing Python code. It depends on `sounddevice` for audio recording, and I have included robust error handling and clear user prompts.

```python
# scripts/enroll_voice.py

"""
Command-Line Interface for managing ARCHER voice authentication profiles.

This tool allows for enrolling new users, listing existing users, and
deleting user profiles.

Usage:
    python scripts/enroll_voice.py list
    python scripts/enroll_voice.py enroll <user_id>
    python scripts/enroll_voice.py delete <user_id>

Dependencies:
    - sounddevice: For audio recording from a microphone.
                   Install with: pip install sounddevice
"""

import argparse
import sys
import numpy as np
from pathlib import Path

# Add project root to sys.path to allow imports from src
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.voice.voice_auth import VoiceAuthenticator, NUM_ENROLLMENT_SAMPLES, EXPECTED_SAMPLE_RATE

try:
    import sounddevice as sd
except ImportError:
    print("Error: The 'sounddevice' library is required for recording audio.")
    print("Please install it using: pip install sounddevice")
    sys.exit(1)

# --- Configuration ---
RECORD_DURATION_S = 4
CHANNELS = 1 # Mono

def record_audio_sample(prompt: str) -> np.ndarray:
    """Records a single audio sample from the default microphone."""
    print(prompt)
    input("Press Enter to start recording...")
    print("Recording...")
    
    audio_data = sd.rec(
        int(RECORD_DURATION_S * EXPECTED_SAMPLE_RATE),
        samplerate=EXPECTED_SAMPLE_RATE,
        channels=CHANNELS,
        dtype='float32'
    )
    sd.wait() # Wait for recording to finish
    
    print(f"Recording complete. ({len(audio_data) / EXPECTED_SAMPLE_RATE:.1f}s captured)\n")
    return audio_data.flatten()

def enroll_flow(args):
    """Handles the user enrollment command."""
    user_id = args.user_id
    print(f"--- Starting Enrollment for User: {user_id} ---")
    print(f"You will be asked to record {NUM_ENROLLMENT_SAMPLES} short voice samples.")
    print("Please speak clearly in a quiet environment.")
    print("-" * 20)

    authenticator = VoiceAuthenticator()
    
    if user_id in authenticator.list_enrolled_users():
        confirm = input(
            f"WARNING: A profile for '{user_id}' already exists. "
            "Do you want to overwrite it? (y/n): "
        ).lower()
        if confirm != 'y':
            print("Enrollment cancelled.")
            return

    samples = []
    phrases = [
        "Say: 'The quick brown fox jumps over the lazy dog.'",
        "Say: 'Never underestimate the power of a good book.'",
        "Say: 'Archer, activate security protocol alpha.'",
    ]
    for i in range(NUM_ENROLLMENT_SAMPLES):
        sample = record_audio_sample(f"Sample {i+1}/{NUM_ENROLLMENT_SAMPLES} | {phrases[i]}")
        samples.append(sample)
    
    print("Processing samples and creating voice profile...")
    try:
        success = authenticator.enroll_user(user_id, samples)
        if success:
            print(f"\n✅ Enrollment successful for user '{user_id}'.")
        else:
            print(f"\n❌ Enrollment failed. Check the logs for more details.")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")

def list_flow(args):
    """Handles the list users command."""
    authenticator = VoiceAuthenticator()
    users = authenticator.list_enrolled_users()
    if not users:
        print("No users are currently enrolled.")
    else:
        print("--- Enrolled Users ---")
        for user in sorted(users):
            print(f"- {user}")

def delete_flow(args):
    """Handles the delete user command."""
    user_id = args.user_id
    authenticator = VoiceAuthenticator()
    
    if user_id not in authenticator.list_enrolled_users():
        print(f"Error: No profile found for user '{user_id}'.")
        return
        
    confirm = input(f"Are you sure you want to delete the profile for '{user_id}'? (y/n): ").lower()
    if confirm == 'y':
        if authenticator.delete_user(user_id):
            print(f"Successfully deleted profile for '{user_id}'.")
        else:
            print(f"Failed to delete profile for '{user_id}'.")
    else:
        print("Deletion cancelled.")

def main():
    """Main function to parse arguments and dispatch commands."""
    parser = argparse.ArgumentParser(description="ARCHER Voice Enrollment CLI")
    subparsers = parser.add_subparsers(dest='command', required=True, help='Available commands')

    # Enroll command
    parser_enroll = subparsers.add_parser('enroll', help='Enroll a new user.')
    parser_enroll.add_argument('user_id', type=str, help='The unique ID for the user to enroll.')
    parser_enroll.set_defaults(func=enroll_flow)

    # List command
    parser_list = subparsers.add_parser('list', help='List all enrolled users.')
    parser_list.set_defaults(func=list_flow)

    # Delete command
    parser_delete = subparsers.add_parser('delete', help='Delete an existing user profile.')
    parser_delete.add_argument('user_id', type=str, help='The ID of the user to delete.')
    parser_delete.set_defaults(func=delete_flow)

    if len(sys.argv) == 1:
        parser.print_help(sys.stderr)
        sys.exit(1)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
```