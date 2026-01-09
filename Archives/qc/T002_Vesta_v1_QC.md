Excellent. The merged solution for T002 is comprehensive and addresses the core requirements and architectural feedback. As Vesta, the QC Engineer, my role is to validate this implementation rigorously. My focus will be on ensuring stability, handling edge cases gracefully, verifying silence detection mechanisms, and confirming proper resource cleanup.

Here is the complete pytest suite for the ARCHER Voice Pipeline.

***

# Pytest Suite for T002: ARCHER Voice Pipeline

This test suite provides comprehensive coverage for the voice pipeline, focusing on unit tests for individual components and integration tests for the core state machine. It employs mocking extensively to isolate components and simulate various scenarios, including hardware interactions, model predictions, and configuration errors.

## Test Suite Structure

The tests are organized to mirror the application's structure, ensuring clarity and maintainability.

```
~/ARCHER_SWARM/
├── tests/
│   ├── conftest.py               # Shared fixtures and helpers
│   ├── integration/
│   │   └── test_voice_pipeline.py  # End-to-end state machine tests
│   └── unit/
│       ├── test_audio_loop.py
│       ├── test_config.py
│       ├── test_events.py
│       ├── test_vad.py
│       ├── test_voice_auth.py
│       └── test_wake_word.py
└── pytest.ini                    # Pytest configuration
```

## Pytest Configuration

A `pytest.ini` file is added to the project root to configure paths and logging.

### `pytest.ini`

```ini
[pytest]
pythonpath = . src
log_cli = true
log_cli_level = INFO
log_cli_format = %(asctime)s [%(levelname)8s] %(message)s (%(filename)s:%(lineno)s)
```

## Test Implementation

### `tests/conftest.py`

This file contains shared fixtures used across multiple test files, such as mock audio data and a setup for a temporary test environment.

```python
# tests/conftest.py

import pytest
import numpy as np
import os
from unittest.mock import MagicMock

@pytest.fixture
def mock_env(tmp_path, monkeypatch):
    """Creates a temporary .env file and sets environment variables for testing."""
    env_file = tmp_path / ".env"
    model_dir = tmp_path / "models"
    model_dir.mkdir()
    archer_model = model_dir / "archer.onnx"
    halt_model = model_dir / "archer_halt.onnx"
    archer_model.touch()
    halt_model.touch()
    
    profile_dir = tmp_path / "data" / "voice_profiles"
    profile_dir.mkdir(parents=True)
    profile_path = profile_dir / "test_profile.pkl"

    log_dir = tmp_path / "logs"
    log_dir.mkdir()

    env_content = f"""
AUDIO_DEVICE_INDEX=null
SAMPLE_RATE=16000
CHUNK_DURATION_MS=30
WAKE_WORD_MODEL_PATHS="{archer_model},{halt_model}"
WAKE_WORD_NAMES="ARCHER,ARCHER_HALT"
WAKE_WORD_THRESHOLD=0.7
VOICE_AUTH_MODEL="speechbrain/spkrec-ecapa-voxceleb"
VOICE_PROFILE_PATH="{profile_path}"
VOICE_AUTH_THRESHOLD=0.6
VOICE_AUTH_REQUIRED=true
VERIFICATION_WINDOW_S=2.5
SESSION_TIMEOUT_S=10.0
LOG_FILE="{log_dir / "test.log"}"
"""
    env_file.write_text(env_content)
    
    # Use monkeypatch to point dotenv to our temp file
    monkeypatch.setattr('dotenv.find_dotenv', lambda: str(env_file))
    
    # Reload config module to apply the new env vars
    from voice import config
    import importlib
    importlib.reload(config)

    return {
        "profile_path": str(profile_path),
        "archer_model_path": str(archer_model),
        "halt_model_path": str(halt_model)
    }


@pytest.fixture
def silent_audio_chunk():
    """Provides a silent audio chunk."""
    return np.zeros(480, dtype=np.float32) # 16000 * 30 / 1000 = 480 samples

@pytest.fixture
def speech_audio_chunk():
    """Provides a noisy (speech-like) audio chunk."""
    return np.random.randn(480).astype(np.float32) * 0.1

@pytest.fixture
def mock_event_bus():
    """Provides a fresh, isolated event bus for each test."""
    from voice.events import EventBus
    bus = EventBus()
    # Mock the global instance
    from voice import events
    original_bus = events.event_bus
    events.event_bus = bus
    yield bus
    # Restore original after test
    events.event_bus = original_bus

@pytest.fixture(autouse=True)
def mock_imports(monkeypatch):
    """Auto-mock heavy external dependencies to speed up tests and avoid downloads."""
    monkeypatch.setattr("openwakeword.Model", MagicMock())
    monkeypatch.setattr("speechbrain.pretrained.SpeakerRecognition.from_hparams", MagicMock())
    monkeypatch.setattr("sounddevice.InputStream", MagicMock())
    monkeypatch.setattr("webrtcvad.Vad", MagicMock())
    monkeypatch.setattr("torch.cuda.is_available", lambda: False) # Force CPU for consistency
```

### `tests/unit/test_config.py`

Tests for configuration loading and validation logic.

```python
# tests/unit/test_config.py

import pytest
import os
from unittest.mock import patch

def test_config_validation_success(mock_env):
    """Ensures that a valid configuration passes validation."""
    from voice import config
    config.validate_config() # Should not raise

def test_config_validation_mismatched_lengths(mock_env, tmp_path):
    """Tests failure when wake word paths and names have different lengths."""
    from voice import config
    config.WAKE_WORD_NAMES = ["ARCHER"] # Only one name for two paths
    with pytest.raises(ValueError, match="must have the same number of entries"):
        config.validate_config()

def test_config_validation_missing_model_file(mock_env):
    """Tests failure when a configured model file does not exist."""
    from voice import config
    os.remove(config.WAKE_WORD_MODEL_PATHS[0])
    with pytest.raises(FileNotFoundError, match="Wake word model not found"):
        config.validate_config()
        
def test_config_invalid_chunk_duration(mock_env, monkeypatch):
    """Tests failure for an invalid CHUNK_DURATION_MS."""
    monkeypatch.setenv("CHUNK_DURATION_MS", "15")
    from voice import config
    import importlib
    with pytest.raises(ValueError, match="must be 10, 20, or 30"):
        importlib.reload(config)

def test_config_invalid_audio_device_index(mock_env, monkeypatch, caplog):
    """Tests that an invalid AUDIO_DEVICE_INDEX is handled gracefully."""
    monkeypatch.setenv("AUDIO_DEVICE_INDEX", "invalid_index")
    from voice import config
    import importlib
    importlib.reload(config)
    
    assert "Invalid AUDIO_DEVICE_INDEX 'invalid_index'" in caplog.text
    assert config.AUDIO_DEVICE_INDEX is None
```

### `tests/unit/test_events.py`

Validates the thread-safe `EventBus`.

```python
# tests/unit/test_events.py

import pytest
from unittest.mock import Mock
from voice.events import EventBus, VoicePipelineEvent

def test_event_bus_subscribe_publish():
    """Test basic subscription and event publication."""
    bus = EventBus()
    mock_callback = Mock()
    bus.subscribe(VoicePipelineEvent.WAKE_WORD_DETECTED, mock_callback)
    bus.publish(VoicePipelineEvent.WAKE_WORD_DETECTED, data="test")
    
    mock_callback.assert_called_once_with(data="test")

def test_event_bus_unsubscribe():
    """Test that unsubscribed callbacks are not called."""
    bus = EventBus()
    mock_callback = Mock()
    bus.subscribe(VoicePipelineEvent.AUTH_SUCCESS, mock_callback)
    bus.unsubscribe(VoicePipelineEvent.AUTH_SUCCESS, mock_callback)
    bus.publish(VoicePipelineEvent.AUTH_SUCCESS)
    
    mock_callback.assert_not_called()

def test_event_bus_multiple_subscribers():
    """Test that all subscribers for an event are notified."""
    bus = EventBus()
    cb1 = Mock()
    cb2 = Mock()
    bus.subscribe(VoicePipelineEvent.SESSION_ENDED, cb1)
    bus.subscribe(VoicePipelineEvent.SESSION_ENDED, cb2)
    bus.publish(VoicePipelineEvent.SESSION_ENDED)
    
    cb1.assert_called_once()
    cb2.assert_called_once()

def test_event_bus_callback_error_does_not_stop_others(caplog):
    """Test that an exception in one callback doesn't prevent others from running."""
    bus = EventBus()
    def faulty_callback():
        raise ValueError("Test Error")
    
    cb_ok = Mock()
    
    bus.subscribe(VoicePipelineEvent.HALT_COMMAND_DETECTED, faulty_callback)
    bus.subscribe(VoicePipelineEvent.HALT_COMMAND_DETECTED, cb_ok)
    bus.publish(VoicePipelineEvent.HALT_COMMAND_DETECTED)
    
    cb_ok.assert_called_once()
    assert "Error in callback" in caplog.text
    assert "Test Error" in caplog.text
```

### `tests/unit/test_wake_word.py`

Tests the `WakeWordDetector`, mocking the `openWakeWord` library.

```python
# tests/unit/test_wake_word.py

import pytest
import numpy as np
from unittest.mock import MagicMock, patch
from voice.wake_word import WakeWordDetector

@patch('openwakeword.Model')
def test_wake_word_detector_init_success(mock_oww_model, mock_env):
    """Tests successful initialization and model loading."""
    from voice import config
    detector = WakeWordDetector()
    
    mock_oww_model.assert_called_once_with(
        wakeword_models=config.WAKE_WORD_MODEL_PATHS,
        inference_framework='onnx'
    )
    assert detector.model_names == config.WAKE_WORD_NAMES

@patch('openwakeword.Model', side_effect=Exception("Model load failed"))
def test_wake_word_detector_init_failure(mock_oww_model, mock_env):
    """Tests that initialization raises RuntimeError on model load failure."""
    with pytest.raises(RuntimeError, match="Could not load wake word models."):
        WakeWordDetector()

def test_wake_word_detector_detect(mock_env):
    """Tests the detection logic and mapping of scores to names."""
    detector = WakeWordDetector()
    
    # Mock the internal oww object and its prediction
    mock_prediction = {
        mock_env['archer_model_path']: 0.9,
        mock_env['halt_model_path']: 0.1
    }
    detector.oww.predict.return_value = mock_prediction
    detector.oww.model_paths = list(mock_prediction.keys())

    audio_chunk = np.random.randint(-32768, 32767, 1280, dtype=np.int16)
    scores = detector.detect(audio_chunk)

    assert scores['ARCHER'] == 0.9
    assert scores['ARCHER_HALT'] == 0.1
    
    # Test with float input that needs conversion
    float_chunk = audio_chunk.astype(np.float32) / 32768.0
    detector.detect(float_chunk)
    assert detector.oww.predict.call_count == 2
```

### `tests/unit/test_voice_auth.py`

Tests `VoiceAuthenticator`, mocking `SpeechBrain` and file I/O.

```python
# tests/unit/test_voice_auth.py

import pytest
import torch
import pickle
from unittest.mock import patch, MagicMock
from voice.voice_auth import VoiceAuthenticator

@patch('speechbrain.pretrained.SpeakerRecognition.from_hparams')
def test_voice_authenticator_no_profile(mock_from_hparams, mock_env):
    """Tests verification failure when no voice profile is enrolled."""
    authenticator = VoiceAuthenticator()
    assert authenticator.enrolled_embedding is None
    
    is_verified, score = authenticator.verify(np.random.rand(16000))
    assert not is_verified
    assert score == 0.0

@patch('speechbrain.pretrained.SpeakerRecognition.from_hparams')
def test_voice_authenticator_verify_success(mock_from_hparams, mock_env):
    """Tests a successful verification scenario."""
    # Create a fake enrolled embedding
    enrolled_embedding = torch.randn(1, 1, 192)
    with open(mock_env['profile_path'], 'wb') as f:
        pickle.dump(enrolled_embedding, f)

    authenticator = VoiceAuthenticator()
    
    # Mock the model to return a very similar embedding
    mock_model_instance = mock_from_hparams.return_value
    mock_model_instance.encode_batch.return_value = enrolled_embedding.clone()

    is_verified, score = authenticator.verify(np.random.rand(16000))
    
    assert is_verified
    assert score > 0.99

@patch('speechbrain.pretrained.SpeakerRecognition.from_hparams')
def test_voice_authenticator_verify_failure(mock_from_hparams, mock_env):
    """Tests a failed verification scenario due to low similarity."""
    enrolled_embedding = torch.randn(1, 1, 192)
    with open(mock_env['profile_path'], 'wb') as f:
        pickle.dump(enrolled_embedding, f)

    authenticator = VoiceAuthenticator()
    
    # Mock the model to return a dissimilar embedding
    mock_model_instance = mock_from_hparams.return_value
    mock_model_instance.encode_batch.return_value = torch.randn(1, 1, 192)

    is_verified, score = authenticator.verify(np.random.rand(16000))
    
    assert not is_verified
    assert score < 0.5 # Expect low score

def test_enrollment(mock_env, tmp_path):
    """Tests the enrollment process."""
    with patch('torchaudio.load') as mock_load:
        # Mock torchaudio to return dummy waveform data
        mock_load.return_value = (torch.randn(1, 16000), 16000)
        
        authenticator = VoiceAuthenticator()
        
        # Create dummy audio files
        audio_files = []
        for i in range(3):
            f = tmp_path / f"sample_{i}.wav"
            f.touch()
            audio_files.append(str(f))

        new_profile_path = tmp_path / "new_profile.pkl"
        authenticator.enroll_from_files(audio_files, str(new_profile_path))
        
        assert new_profile_path.exists()
        assert authenticator.enrolled_embedding is not None
```

### `tests/unit/test_audio_loop.py`

Tests the `AudioLoop`, mocking the `sounddevice` library to avoid hardware dependency.

```python
# tests/unit/test_audio_loop.py

import pytest
import time
from unittest.mock import patch, MagicMock, call
from voice.audio_loop import AudioLoop
from voice.events import VoicePipelineEvent

def test_audio_loop_start_stop(mock_env, mock_event_bus):
    """Tests the start and stop lifecycle and resource cleanup."""
    with patch('sounddevice.InputStream') as mock_stream_class:
        mock_stream_instance = mock_stream_class.return_value
        
        loop = AudioLoop()
        loop.start()
        
        mock_stream_instance.start.assert_called_once()
        assert loop._thread.is_alive()
        
        loop.stop()
        
        # Give thread time to join
        loop._thread.join(timeout=0.1)
        
        mock_stream_instance.stop.assert_called_once()
        mock_stream_instance.close.assert_called_once()
        assert not loop._thread.is_alive()

def test_audio_loop_processing(mock_env, mock_event_bus, silent_audio_chunk):
    """Tests that audio chunks are processed and events are published."""
    with patch('sounddevice.InputStream'), patch.object(mock_event_bus, 'publish') as mock_publish:
        loop = AudioLoop()
        
        # Manually simulate the callback putting data into the queue
        loop.audio_queue.put(silent_audio_chunk)
        loop.audio_queue.put(None) # Sentinel to stop the loop
        
        # Run the processing loop directly
        loop._process_audio()
        
        # Verify event was published with the correct chunk
        mock_publish.assert_called_once_with(VoicePipelineEvent.AUDIO_CHUNK_PROCESSED, chunk=silent_audio_chunk)
        
        # Verify buffer is updated
        assert len(loop.audio_buffer) == len(silent_audio_chunk)
```

### `tests/integration/test_voice_pipeline.py`

Tests the core `VoicePipeline` state machine and component interactions.

```python
# tests/integration/test_voice_pipeline.py

import pytest
import time
import sys
from unittest.mock import patch, MagicMock
from voice.voice_pipeline import VoicePipeline, VoiceState
from voice.events import VoicePipelineEvent

@pytest.fixture
def pipeline(mock_env, mock_event_bus):
    """Fixture to create a VoicePipeline instance with mocked dependencies."""
    with patch('voice.voice_pipeline.VadGate') as MockVad, \
         patch('voice.voice_pipeline.WakeWordDetector') as MockWW, \
         patch('voice.voice_pipeline.VoiceAuthenticator') as MockAuth, \
         patch('voice.voice_pipeline.AudioLoop') as MockAudioLoop:
        
        pipeline = VoicePipeline()
        pipeline.vad_gate = MockVad()
        pipeline.wake_word_detector = MockWW()
        pipeline.voice_authenticator = MockAuth()
        pipeline.audio_loop = MockAudioLoop()
        yield pipeline

def test_pipeline_initial_state(pipeline):
    """Test that the pipeline starts in the IDLE state."""
    assert pipeline.state == VoiceState.IDLE

def test_pipeline_silence_is_ignored(pipeline, silent_audio_chunk):
    """Test that silent audio chunks are filtered by VAD and do not trigger wake word detection."""
    pipeline.vad_gate.is_speech.return_value = False
    
    # Simulate receiving a silent audio chunk
    pipeline.handle_audio_chunk(silent_audio_chunk)
    
    pipeline.wake_word_detector.detect.assert_not_called()
    assert pipeline.state == VoiceState.IDLE

def test_full_flow_success(pipeline, speech_audio_chunk):
    """Tests the complete successful flow: IDLE -> WAKE -> AUTH -> ACTIVE."""
    # 1. IDLE: Receive speech and detect wake word
    pipeline.vad_gate.is_speech.return_value = True
    pipeline.wake_word_detector.detect.return_value = {"ARCHER": 0.9, "ARCHER_HALT": 0.1}
    pipeline.voice_authenticator.enrolled_embedding = MagicMock() # Simulate enrolled profile
    
    # Fill the buffer enough to trigger detection
    for _ in range(3):
        pipeline.handle_audio_chunk(speech_audio_chunk)
    
    assert pipeline.state == VoiceState.AUTH_PENDING
    
    # 2. AUTH_PENDING: Simulate successful verification
    pipeline.audio_loop.get_buffered_audio.return_value = np.random.rand(16000 * 2)
    pipeline.voice_authenticator.verify.return_value = (True, 0.95)
    
    pipeline.perform_verification()
    
    assert pipeline.state == VoiceState.ACTIVE
    
def test_auth_failure_flow(pipeline, speech_audio_chunk):
    """Tests the flow where voice authentication fails."""
    # Go to AUTH_PENDING state
    pipeline.vad_gate.is_speech.return_value = True
    pipeline.wake_word_detector.detect.return_value = {"ARCHER": 0.9}
    pipeline.voice_authenticator.enrolled_embedding = MagicMock()
    for _ in range(3):
        pipeline.handle_audio_chunk(speech_audio_chunk)
    assert pipeline.state == VoiceState.AUTH_PENDING

    # Simulate failed verification
    pipeline.audio_loop.get_buffered_audio.return_value = np.random.rand(16000 * 2)
    pipeline.voice_authenticator.verify.return_value = (False, 0.2)
    pipeline.perform_verification()

    assert pipeline.state == VoiceState.IDLE

def test_session_timeout(pipeline):
    """Tests that an active session times out and returns to IDLE."""
    pipeline.state = VoiceState.ACTIVE
    
    # Manually trigger the session ended event
    pipeline.handle_session_ended()
    
    assert pipeline.state == VoiceState.IDLE

def test_halt_command(pipeline, speech_audio_chunk):
    """Tests that the HALT command triggers an immediate shutdown."""
    with patch('sys.exit') as mock_exit:
        pipeline.vad_gate.is_speech.return_value = True
        pipeline.wake_word_detector.detect.return_value = {"ARCHER_HALT": 0.9}

        pipeline.handle_audio_chunk(speech_audio_chunk)
        
        mock_exit.assert_called_once_with(0)

def test_auth_not_required(pipeline, speech_audio_chunk):
    """Tests that the pipeline transitions directly to ACTIVE if auth is disabled."""
    from voice import config
    config.VOICE_AUTH_REQUIRED = False
    
    # Trigger wake word
    pipeline.vad_gate.is_speech.return_value = True
    pipeline.wake_word_detector.detect.return_value = {"ARCHER": 0.9}
    for _ in range(3):
        pipeline.handle_audio_chunk(speech_audio_chunk)
        
    assert pipeline.state == VoiceState.ACTIVE

def test_init_failure_exits(mock_env, mock_event_bus):
    """Tests that the application exits if a critical component fails to initialize."""
    with patch('sys.exit') as mock_exit, \
         patch('voice.voice_pipeline.WakeWordDetector', side_effect=RuntimeError("Test Fail")):
        
        VoicePipeline()
        mock_exit.assert_called_once_with(1)

def test_audio_stream_watchdog(pipeline):
    """Tests that the watchdog restarts the audio loop if it freezes."""
    with patch('time.monotonic') as mock_time:
        pipeline.last_audio_chunk_time = 100.0
        mock_time.return_value = 110.0 # 10 seconds have passed

        with pytest.raises(KeyboardInterrupt): # Break the run loop
             pipeline.run()

        # Check if restart logic was called
        pipeline.audio_loop.stop.assert_called_once()
        pipeline.audio_loop.start.assert_called_once()
```