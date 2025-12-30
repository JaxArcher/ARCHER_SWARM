"""
Unit tests for the VoiceAuthenticator class using mocking.

These tests patch the SpeechBrain EncoderClassifier to isolate the class logic,
ensuring fast and reliable execution without actual model dependencies.
"""

import pickle
import time
import pytest
import numpy as np
import torch
from pathlib import Path
from unittest.mock import patch, MagicMock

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
AUDIO_DURATION_S = 1
MOCK_EMBEDDING_DIM = 192

@pytest.fixture
def mock_classifier():
    """Fixture to mock the SpeechBrain EncoderClassifier."""
    mock = MagicMock()
    # Mock encode_batch to return a predictable tensor based on the input's sum.
    # This allows deterministic testing of similarity logic.
    def mock_encode(tensors):
        embeddings = []
        for tensor in tensors:
            # Create a simple, predictable embedding
            embedding = torch.full((1, MOCK_EMBEDDING_DIM), tensor.mean().item())
            embeddings.append(embedding)
        return torch.cat(embeddings, dim=0)
    mock.encode_batch = mock_encode
    return mock

@pytest.fixture
def mock_audio_samples():
    """Generates a list of distinct mock audio samples."""
    return [
        np.ones(SAMPLE_RATE * AUDIO_DURATION_S, dtype=np.float32) * 1.0,
        np.ones(SAMPLE_RATE * AUDIO_DURATION_S, dtype=np.float32) * 2.0,
        np.ones(SAMPLE_RATE * AUDIO_DURATION_S, dtype=np.float32) * 3.0,
    ]

# The patch is applied to all tests in this class
@patch('src.voice.voice_auth.EncoderClassifier.from_hparams')
class TestVoiceAuthenticatorWithMock:

    def test_initialization(self, mock_from_hparams, tmp_path):
        mock_from_hparams.return_value = mock_classifier()
        authenticator = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        
        mock_from_hparams.assert_called_once()
        assert authenticator.profiles_dir == tmp_path
        assert tmp_path.exists()

    def test_enrollment_success(self, mock_from_hparams, tmp_path, mock_audio_samples):
        mock_from_hparams.return_value = mock_classifier()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        
        auth.enroll_user(TEST_USER, mock_audio_samples)
        profile_path = tmp_path / f"{TEST_USER}_profile.pkl"
        assert profile_path.exists()

        # Verify the content of the pickled file
        with open(profile_path, 'rb') as f:
            embedding = pickle.load(f)
        
        # Mean of inputs is (1+2+3)/3 = 2. Mock embedding will be a vector of 2s.
        assert isinstance(embedding, np.ndarray)
        assert embedding.shape == (MOCK_EMBEDDING_DIM,)
        assert np.allclose(embedding, 2.0)

    def test_enrollment_failure_wrong_sample_count(self, mock_from_hparams, tmp_path):
        mock_from_hparams.return_value = mock_classifier()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path))
        with pytest.raises(EnrollmentError, match="requires exactly 3"):
            auth.enroll_user(TEST_USER, [np.ones(10), np.ones(10)])

    def test_verification_success(self, mock_from_hparams, tmp_path, mock_audio_samples):
        mock_from_hparams.return_value = mock_classifier()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        auth.enroll_user(TEST_USER, mock_audio_samples)
        
        # This audio sample's mean is 2.0, which will perfectly match the profile embedding
        good_sample = np.ones(SAMPLE_RATE, dtype=np.float32) * 2.0
        is_verified = auth.verify_speaker(good_sample, TEST_USER, threshold=0.99)
        assert is_verified

    def test_verification_failure(self, mock_from_hparams, tmp_path, mock_audio_samples):
        mock_from_hparams.return_value = mock_classifier()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        auth.enroll_user(TEST_USER, mock_audio_samples)

        # This audio sample's mean is 100.0, which will be completely different
        bad_sample = np.ones(SAMPLE_RATE, dtype=np.float32) * 100.0
        is_verified = auth.verify_speaker(bad_sample, TEST_USER, threshold=0.99)
        assert not is_verified

    def test_verification_profile_not_found(self, mock_from_hparams, tmp_path):
        mock_from_hparams.return_value = mock_classifier()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path))
        with pytest.raises(ProfileNotFoundError):
            auth.verify_speaker(np.ones(10), "unknown_user")

    def test_session_management(self, mock_from_hparams, tmp_path, mock_audio_samples):
        mock_from_hparams.return_value = mock_classifier()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        auth.session_duration = 0.1 # Short duration for testing
        auth.enroll_user(TEST_USER, mock_audio_samples)
        
        # No session initially
        assert auth.get_authenticated_user() is None
        
        # Verification success starts session
        auth.verify_speaker(mock_audio_samples[1], TEST_USER)
        assert auth.get_authenticated_user() == TEST_USER
        
        # Session expires
        time.sleep(0.15)
        assert auth.get_authenticated_user() is None
        
        # Session can be refreshed
        auth.verify_speaker(mock_audio_samples[1], TEST_USER)
        time.sleep(0.05)
        auth.refresh_session()
        time.sleep(0.06)
        assert auth.get_authenticated_user() == TEST_USER

    def test_delete_user_ends_session(self, mock_from_hparams, tmp_path, mock_audio_samples):
        mock_from_hparams.return_value = mock_classifier()
        auth = VoiceAuthenticator(profiles_dir=str(tmp_path), device="cpu")
        auth.enroll_user(TEST_USER, mock_audio_samples)
        
        # Start a session for the user
        auth.verify_speaker(mock_audio_samples[0], TEST_USER)
        assert auth.get_authenticated_user() == TEST_USER
        
        # Delete the user
        auth.delete_user(TEST_USER)
        
        # Verify user is gone AND session is ended
        assert TEST_USER not in auth.list_enrolled_users()
        assert auth.get_authenticated_user() is None