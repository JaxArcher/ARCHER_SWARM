Excellent. The merged `VoiceAuthenticator` module provides a solid foundation, but a system is only as strong as its tests. As Vesta, the QC Engineer, my role is to forge a test suite that is relentless in its pursuit of flaws, ensuring the final deliverable is not just functional, but truly resilient.

I have completed my audit of the provided code and developed a comprehensive test plan focusing on edge cases, robust resource management, and complete isolation from external systems.

Here is the definitive pytest suite.

---

### 1. `tests/test_voice_auth.py` (Revised and Expanded)

This suite thoroughly tests the `VoiceAuthenticator` class. I have retained the excellent model-mocking strategy and expanded it with tests for initialization failures, I/O errors, cache behavior, and precise, sleep-free session management validation. I have also ensured that test-generated logs are properly sandboxed and cleaned up.

```python
# tests/test_voice_auth.py

"""
Comprehensive unit tests for the VoiceAuthenticator class.

Authored by Vesta, QC Engineer.

This suite validates core logic, edge cases, error handling, resource
management, and session lifecycle. It uses extensive mocking to ensure tests are
fast, deterministic, and isolated from the network, filesystem (beyond tmp),
and machine learning model dependencies.
"""

import pickle
import time
import pytest
import numpy as np
import torch
import logging
from pathlib import Path
from unittest.mock import patch, MagicMock, mock_open

# Adjust path to import from src
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.voice.voice_auth import (
    VoiceAuthenticator,
    EnrollmentError,
    VerificationError,
    ProfileNotFoundError,
    VoiceAuthError,
    NUM_ENROLLMENT_SAMPLES
)

# --- Test Constants ---
TEST_USER_A = "ves"
TEST_USER_B = "arc"
SAMPLE_RATE = 16000
AUDIO_DURATION_S = 1
MOCK_EMBEDDING_DIM = 192

# --- Fixtures ---

@pytest.fixture(autouse=True)
def sandbox_logging(tmp_path):
    """
    Fixture to redirect logging to a temporary directory during tests.
    This prevents tests from polluting the project's 'logs' directory.
    """
    log_dir = tmp_path / "test_logs"
    log_file = log_dir / "test_voice_auth.log"
    
    # Patch the logging configuration within the module
    with patch('src.voice.voice_auth.log_dir', log_dir):
        # Re-apply basicConfig to use the new patched path
        # It's important to capture the logger from the module under test
        module_logger = logging.getLogger('src.voice.voice_auth')
        
        # Remove existing handlers to avoid duplicate logs
        for handler in module_logger.handlers[:]:
            module_logger.removeHandler(handler)
        
        handler = logging.FileHandler(log_file)
        module_logger.addHandler(handler)
        
        yield # Run the test
        
        # Teardown: close and remove the handler
        handler.close()
        for handler in module_logger.handlers[:]:
            module_logger.removeHandler(handler)


@pytest.fixture
def mock_classifier():
    """Fixture to mock the SpeechBrain EncoderClassifier."""
    mock = MagicMock()
    
    # A deterministic mock: embedding is a vector of the input audio's mean value.
    def mock_encode(tensors):
        embeddings = []
        for tensor in tensors:
            embedding = torch.full((1, MOCK_EMBEDDING_DIM), tensor.mean().item())
            embeddings.append(embedding)
        # Speechbrain returns (batch, 1, embedding_dim)
        return torch.cat(embeddings, dim=0).unsqueeze(1)
        
    mock.encode_batch = mock_encode
    return mock

@pytest.fixture
def mock_audio_samples():
    """Generates a list of distinct mock audio samples for enrollment."""
    return [
        np.ones(SAMPLE_RATE * AUDIO_DURATION_S, dtype=np.float32) * 1.0,
        np.ones(SAMPLE_RATE * AUDIO_DURATION_S, dtype=np.float32) * 2.0,
        np.ones(SAMPLE_RATE * AUDIO_DURATION_S, dtype=np.float32) * 3.0,
    ]

@pytest.fixture
def authenticator(tmp_path, mock_classifier):
    """Provides a fully initialized VoiceAuthenticator with a mocked backend."""
    with patch('src.voice.voice_auth.EncoderClassifier.from_hparams', return_value=mock_classifier):
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        yield auth


# --- Test Classes ---

class TestInitialization:
    @patch('src.voice.voice_auth.EncoderClassifier.from_hparams')
    def test_initialization_success(self, mock_from_hparams, tmp_path):
        """Verify successful instantiation and directory creation."""
        mock_from_hparams.return_value = MagicMock()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        
        mock_from_hparams.assert_called_once()
        assert auth.profiles_dir == tmp_path
        assert tmp_path.exists()

    @patch('src.voice.voice_auth.EncoderClassifier.from_hparams', side_effect=Exception("ModelHubConnectionError"))
    def test_initialization_model_load_failure(self, mock_from_hparams, tmp_path):
        """Verify VoiceAuthError is raised if the model fails to load."""
        with pytest.raises(VoiceAuthError, match="Could not initialize"):
            VoiceAuthenticator(profiles_dir=str(tmp_path))

    @patch('src.voice.voice_auth.EncoderClassifier.from_hparams')
    @patch('pathlib.Path.mkdir', side_effect=OSError("Permission denied"))
    def test_initialization_dir_creation_failure(self, mock_mkdir, mock_from_hparams, tmp_path):
        """Verify VoiceAuthError is raised if the profiles directory cannot be created."""
        with pytest.raises(VoiceAuthError, match="Could not create profiles directory"):
            VoiceAuthenticator(profiles_dir=str(tmp_path))

class TestEnrollment:
    def test_enrollment_success(self, authenticator, mock_audio_samples, tmp_path):
        """Verify a user can be successfully enrolled and the profile is correct."""
        result = authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        assert result is True
        
        profile_path = tmp_path / f"{TEST_USER_A}_profile.pkl"
        assert profile_path.exists()

        with open(profile_path, 'rb') as f:
            embedding = pickle.load(f)
        
        # Mean of inputs is (1+2+3)/3 = 2. Mock embedding will be a vector of 2s.
        assert isinstance(embedding, np.ndarray)
        assert embedding.shape == (MOCK_EMBEDDING_DIM,)
        assert np.allclose(embedding, 2.0)

    def test_enrollment_overwrite_existing(self, authenticator, mock_audio_samples):
        """Verify that enrolling an existing user overwrites their profile."""
        # First enrollment
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        original_profile = authenticator._load_profile(TEST_USER_A)
        assert np.allclose(original_profile, 2.0)
        
        # Second enrollment with different audio
        new_samples = [s * 2 for s in mock_audio_samples] # Means will be 2, 4, 6
        authenticator.enroll_user(TEST_USER_A, new_samples)
        new_profile = authenticator._load_profile(TEST_USER_A) # Should be fresh, not cached
        
        # New mean is (2+4+6)/3 = 4
        assert np.allclose(new_profile, 4.0)

    @pytest.mark.parametrize("user_id", [None, "", 123])
    def test_enrollment_invalid_user_id(self, authenticator, mock_audio_samples, user_id):
        """Verify EnrollmentError on invalid user_id types or empty strings."""
        with pytest.raises(EnrollmentError, match="must be a non-empty string"):
            authenticator.enroll_user(user_id, mock_audio_samples)

    def test_enrollment_wrong_sample_count(self, authenticator):
        """Verify EnrollmentError if the number of samples is not correct."""
        with pytest.raises(EnrollmentError, match=f"requires exactly {NUM_ENROLLMENT_SAMPLES}"):
            authenticator.enroll_user(TEST_USER_A, [np.ones(10)])

    def test_enrollment_io_error_on_save(self, authenticator, mock_audio_samples):
        """Verify EnrollmentError is raised on file system errors during save."""
        with patch('builtins.open', mock_open()) as mock_file:
            mock_file.side_effect = IOError("Disk full")
            with pytest.raises(EnrollmentError, match="Failed to process audio or save profile"):
                authenticator.enroll_user(TEST_USER_A, mock_audio_samples)

class TestVerification:
    def test_verification_success(self, authenticator, mock_audio_samples):
        """Verify a matching voice sample passes verification."""
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        
        # Profile embedding is a vector of 2.0. This sample will also produce that.
        matching_sample = np.ones(SAMPLE_RATE, dtype=np.float32) * 2.0
        is_verified = authenticator.verify_speaker(matching_sample, TEST_USER_A, threshold=0.99)
        assert is_verified is True

    def test_verification_failure(self, authenticator, mock_audio_samples):
        """Verify a non-matching voice sample fails verification."""
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)

        # This sample will produce an embedding of 100.0, very different from the profile's 2.0.
        non_matching_sample = np.ones(SAMPLE_RATE, dtype=np.float32) * 100.0
        is_verified = authenticator.verify_speaker(non_matching_sample, TEST_USER_A, threshold=0.99)
        assert is_verified is False

    def test_verification_profile_not_found(self, authenticator):
        """Verify ProfileNotFoundError for a non-enrolled user."""
        with pytest.raises(ProfileNotFoundError, match="No profile found for user_id 'unknown_user'"):
            authenticator.verify_speaker(np.ones(10), "unknown_user")

    @pytest.mark.parametrize("threshold", [-0.1, 0.0, 1.1])
    def test_verification_invalid_threshold(self, authenticator, threshold):
        """Verify VerificationError on out-of-bounds thresholds."""
        with pytest.raises(VerificationError, match="Threshold must be between 0.0 and 1.0"):
            # We don't need a real profile for this check
            with patch.object(authenticator, '_load_profile', return_value=np.ones(MOCK_EMBEDDING_DIM)):
                 authenticator.verify_speaker(np.ones(10), TEST_USER_A, threshold=threshold)

class TestFileAndCacheManagement:
    def test_list_enrolled_users(self, authenticator, mock_audio_samples):
        """Verify listing of enrolled users."""
        assert authenticator.list_enrolled_users() == []
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        assert authenticator.list_enrolled_users() == [TEST_USER_A]
        authenticator.enroll_user(TEST_USER_B, mock_audio_samples)
        assert sorted(authenticator.list_enrolled_users()) == sorted([TEST_USER_A, TEST_USER_B])

    def test_delete_user(self, authenticator, mock_audio_samples, tmp_path):
        """Verify user deletion removes the profile file."""
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        profile_path = tmp_path / f"{TEST_USER_A}_profile.pkl"
        assert profile_path.exists()
        
        result = authenticator.delete_user(TEST_USER_A)
        assert result is True
        assert not profile_path.exists()
        assert TEST_USER_A not in authenticator.list_enrolled_users()

    def test_delete_nonexistent_user(self, authenticator):
        """Verify deleting a non-existent user returns False."""
        assert authenticator.delete_user("ghost_user") is False

    def test_lru_cache_on_load_profile(self, authenticator, mock_audio_samples):
        """Verify that the profile is read from disk only once per user."""
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        
        with patch('builtins.open', mock_open(read_data=pickle.dumps(np.ones(1)))) as mock_file:
            # First call should trigger a read
            authenticator._load_profile(TEST_USER_A)
            mock_file.assert_called_once()
            
            # Subsequent calls should hit the cache
            authenticator._load_profile(TEST_USER_A)
            authenticator._load_profile(TEST_USER_A)
            mock_file.assert_called_once() # Still only called once

    def test_cache_invalidation_on_delete(self, authenticator, mock_audio_samples):
        """Verify that deleting a user clears their profile from the cache."""
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        
        # Load into cache
        authenticator._load_profile(TEST_USER_A)
        assert authenticator._load_profile.cache_info().currsize == 1
        
        # Delete user
        authenticator.delete_user(TEST_USER_A)
        assert authenticator._load_profile.cache_info().currsize == 0

    def test_load_corrupted_profile(self, authenticator, tmp_path):
        """Verify that a corrupted pickle file is handled gracefully and returns None."""
        profile_path = tmp_path / f"{TEST_USER_A}_profile.pkl"
        with open(profile_path, 'wb') as f:
            f.write(b"this is not a pickle file")
            
        # The method should catch the UnpicklingError and return None, not raise it.
        profile = authenticator._load_profile(TEST_USER_A)
        assert profile is None
        # Subsequent attempt to verify should fail cleanly
        with pytest.raises(ProfileNotFoundError):
            authenticator.verify_speaker(np.ones(10), TEST_USER_A)


class TestSessionManagement:
    @patch('time.time')
    def test_session_lifecycle(self, mock_time, authenticator, mock_audio_samples):
        """Verify the full session lifecycle: start, check, expire, and end."""
        authenticator.session_duration = 10.0
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        matching_sample = np.ones(SAMPLE_RATE, dtype=np.float32) * 2.0
        
        # 1. Initial state: No session
        mock_time.return_value = 1000.0
        assert authenticator.get_authenticated_user() is None
        
        # 2. Verification starts session
        authenticator.verify_speaker(matching_sample, TEST_USER_A)
        assert authenticator.get_authenticated_user() == TEST_USER_A
        
        # 3. Session is valid before expiry
        mock_time.return_value = 1009.9
        assert authenticator.get_authenticated_user() == TEST_USER_A
        
        # 4. Session expires
        mock_time.return_value = 1010.1
        assert authenticator.get_authenticated_user() is None
        
        # 5. Manual end_session works
        mock_time.return_value = 1011.0
        authenticator.verify_speaker(matching_sample, TEST_USER_A) # New session
        assert authenticator.get_authenticated_user() == TEST_USER_A
        authenticator.end_session()
        assert authenticator.get_authenticated_user() is None

    @patch('time.time')
    def test_session_refresh(self, mock_time, authenticator):
        """Verify that refresh_session extends the session lifetime."""
        authenticator.session_duration = 10.0
        # Manually create a session for testing refresh in isolation
        authenticator._start_session(TEST_USER_A)
        
        mock_time.return_value = 1000.0
        authenticator._current_session['expires_at'] = 1010.0

        # Advance time close to expiry
        mock_time.return_value = 1008.0
        authenticator.refresh_session()
        
        # Check that expiry has been pushed forward
        assert authenticator._current_session['expires_at'] == 1008.0 + 10.0
        
        # Verify user is still authenticated after original expiry time
        mock_time.return_value = 1012.0
        assert authenticator.get_authenticated_user() == TEST_USER_A

    def test_delete_user_ends_active_session(self, authenticator, mock_audio_samples):
        """Verify that deleting a user also terminates their active session."""
        authenticator.enroll_user(TEST_USER_A, mock_audio_samples)
        
        # Start a session
        matching_sample = np.ones(SAMPLE_RATE, dtype=np.float32) * 2.0
        authenticator.verify_speaker(matching_sample, TEST_USER_A)
        assert authenticator.get_authenticated_user() == TEST_USER_A
        
        # Delete the user
        authenticator.delete_user(TEST_USER_A)
        
        # Verify session is terminated
        assert authenticator.get_authenticated_user() is None

```

### 2. `tests/test_enroll_cli.py` (New)

This new test suite is dedicated to the command-line interface. It completely mocks all external interactions (`VoiceAuthenticator`, `sounddevice`, `input`, `print`) to test the CLI's argument parsing, user interaction flows, and output in total isolation.

```python
# tests/test_enroll_cli.py

"""
Unit tests for the Voice Enrollment Command-Line Interface.

Authored by Vesta, QC Engineer.

This suite tests the CLI logic in `scripts/enroll_voice.py` by mocking all
external dependencies, including the VoiceAuthenticator, sounddevice for audio
recording, and user input. It verifies argument parsing, command dispatching,
and expected stdout/stderr messages.
"""

import pytest
import numpy as np
from unittest.mock import patch, MagicMock

# The module to test is a script, so we import it carefully
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scripts.enroll_voice as enroll_cli

# --- Test Constants ---
TEST_USER = "cli_user"
SAMPLE_RATE = 16000
RECORD_DURATION = 4

@pytest.fixture
def mock_auth_class():
    """Mocks the VoiceAuthenticator class and its instance methods."""
    mock_instance = MagicMock()
    mock_instance.list_enrolled_users.return_value = []
    mock_instance.enroll_user.return_value = True
    mock_instance.delete_user.return_value = True

    # Use a patch on the class to return our controlled instance
    with patch('scripts.enroll_voice.VoiceAuthenticator', return_value=mock_instance) as mock_class:
        yield mock_class, mock_instance

# --- Test Cases ---

def test_list_users_empty(mock_auth_class, capsys):
    """Verify 'list' command output when no users are enrolled."""
    mock_class, mock_instance = mock_auth_class
    mock_instance.list_enrolled_users.return_value = []

    with patch.object(sys, 'argv', ['enroll_voice.py', 'list']):
        enroll_cli.main()
    
    captured = capsys.readouterr()
    assert "No users are currently enrolled" in captured.out

def test_list_users_with_data(mock_auth_class, capsys):
    """Verify 'list' command output with enrolled users."""
    mock_class, mock_instance = mock_auth_class
    mock_instance.list_enrolled_users.return_value = ["ves", "col", "arc"]

    with patch.object(sys, 'argv', ['enroll_voice.py', 'list']):
        enroll_cli.main()
    
    captured = capsys.readouterr()
    assert "- ves" in captured.out
    assert "- col" in captured.out
    assert "- arc" in captured.out

@patch('scripts.enroll_voice.sd')
def test_enroll_flow_success(mock_sd, mock_auth_class, capsys):
    """Verify the 'enroll' command flow with mocked recording and user input."""
    mock_class, mock_instance = mock_auth_class
    
    # Mock sounddevice to return fake audio
    mock_audio = np.zeros(SAMPLE_RATE * RECORD_DURATION, dtype='float32')
    mock_sd.rec.return_value = mock_audio
    
    # Mock user input for confirmations
    with patch('builtins.input', return_value=""), \
         patch.object(sys, 'argv', ['enroll_voice.py', 'enroll', TEST_USER]):
        
        enroll_cli.main()

    # Verify VoiceAuthenticator.enroll_user was called correctly
    mock_instance.enroll_user.assert_called_once()
    args, kwargs = mock_instance.enroll_user.call_args
    assert args[0] == TEST_USER
    assert len(args[1]) == 3 # 3 samples
    
    captured = capsys.readouterr()
    assert f"Enrollment successful for user '{TEST_USER}'" in captured.out

@patch('scripts.enroll_voice.sd')
def test_enroll_overwrite_confirm(mock_sd, mock_auth_class, capsys):
    """Verify the overwrite confirmation flow during enrollment."""
    mock_class, mock_instance = mock_auth_class
    mock_instance.list_enrolled_users.return_value = [TEST_USER]
    
    with patch('builtins.input', return_value="y"), \
         patch.object(sys, 'argv', ['enroll_voice.py', 'enroll', TEST_USER]):
        
        enroll_cli.main()

    assert mock_instance.enroll_user.called
    captured = capsys.readouterr()
    assert f"Enrollment successful" in captured.out

@patch('scripts.enroll_voice.sd')
def test_enroll_overwrite_cancel(mock_sd, mock_auth_class, capsys):
    """Verify cancellation of the overwrite flow."""
    mock_class, mock_instance = mock_auth_class
    mock_instance.list_enrolled_users.return_value = [TEST_USER]
    
    with patch('builtins.input', return_value="n"), \
         patch.object(sys, 'argv', ['enroll_voice.py', 'enroll', TEST_USER]):
        
        enroll_cli.main()

    assert not mock_instance.enroll_user.called
    captured = capsys.readouterr()
    assert "Enrollment cancelled" in captured.out

def test_delete_user_success(mock_auth_class, capsys):
    """Verify the 'delete' command with 'y' confirmation."""
    mock_class, mock_instance = mock_auth_class
    mock_instance.list_enrolled_users.return_value = [TEST_USER]

    with patch('builtins.input', return_value="y"), \
         patch.object(sys, 'argv', ['enroll_voice.py', 'delete', TEST_USER]):

        enroll_cli.main()
    
    mock_instance.delete_user.assert_called_with(TEST_USER)
    captured = capsys.readouterr()
    assert f"Successfully deleted profile for '{TEST_USER}'" in captured.out

def test_delete_user_cancel(mock_auth_class, capsys):
    """Verify the 'delete' command with 'n' confirmation."""
    mock_class, mock_instance = mock_auth_class
    mock_instance.list_enrolled_users.return_value = [TEST_USER]

    with patch('builtins.input', return_value="n"), \
         patch.object(sys, 'argv', ['enroll_voice.py', 'delete', TEST_USER]):

        enroll_cli.main()
    
    assert not mock_instance.delete_user.called
    captured = capsys.readouterr()
    assert "Deletion cancelled" in captured.out

def test_delete_nonexistent_user(mock_auth_class, capsys):
    """Verify correct error message when deleting a user that doesn't exist."""
    mock_class, mock_instance = mock_auth_class
    mock_instance.list_enrolled_users.return_value = ["other_user"]
    
    with patch.object(sys, 'argv', ['enroll_voice.py', 'delete', TEST_USER]):
        enroll_cli.main()
    
    captured = capsys.readouterr()
    assert f"Error: No profile found for user '{TEST_USER}'" in captured.out

def test_cli_no_args(capsys):
    """Verify that calling the script with no arguments prints help."""
    with patch.object(sys, 'argv', ['enroll_voice.py']), pytest.raises(SystemExit):
        enroll_cli.main()
    
    captured = capsys.readouterr()
    assert "usage: enroll_voice.py" in captured.err
    assert "Available commands" in captured.err

```