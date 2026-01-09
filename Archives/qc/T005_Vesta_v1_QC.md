Of course. As Vesta, my purpose is to ensure our software is robust, reliable, and bug-free. A solid foundation of tests is non-negotiable for a high-performance system like this.

Here is the comprehensive pytest suite for the T005 implementation. I have broken it down into two files, one for each module, to maintain clarity and focus. These tests cover the producer-consumer architecture, state transitions, resource cleanup, and critical edge cases that could cause instability in a real-world, long-running application.

---

### `tests/test_fillers.py`

This suite validates the `FillerAudioPlayer`, focusing on its file handling, non-blocking playback, and state management.

```python
# tests/test_fillers.py

import threading
import logging
from pathlib import Path
from unittest.mock import patch, MagicMock, call

import pytest
import numpy as np

from src.voice.fillers import FillerAudioPlayer, create_placeholder_fillers

# Fixtures for test setup
@pytest.fixture
def mock_sounddevice():
    """Mocks the sounddevice library."""
    with patch('src.voice.fillers.sd') as mock_sd:
        # Use an Event to simulate sd.wait() blocking
        wait_event = threading.Event()

        def mock_wait():
            wait_event.wait(timeout=1) # Block until event is set
            wait_event.clear()
            
        mock_sd.wait.side_effect = mock_wait
        # Attach the event so tests can control the block
        mock_sd.unblock_wait = wait_event.set
        yield mock_sd

@pytest.fixture
def mock_soundfile():
    """Mocks the soundfile library."""
    with patch('src.voice.fillers.sf') as mock_sf:
        yield mock_sf

@pytest.fixture
def fillers_dir(tmp_path):
    """Creates a temporary directory for filler audio files."""
    return tmp_path / "fillers"

# --- Test Suite for FillerAudioPlayer ---

class TestFillerAudioPlayer:
    def test_initialization_successful_load(self, fillers_dir, mock_soundfile):
        """Verify fillers are loaded correctly from a valid directory."""
        # Arrange
        fillers_dir.mkdir()
        (fillers_dir / "hmm.wav").touch()
        (fillers_dir / "uh.wav").touch()
        
        mock_soundfile.read.return_value = (np.array([1, 2]), 22050)

        # Act
        player = FillerAudioPlayer(fillers_dir)

        # Assert
        assert len(player._filler_clips) == 2
        assert mock_soundfile.read.call_count == 2

    def test_initialization_directory_not_found(self, fillers_dir, caplog):
        """Verify a warning is logged if the fillers directory does not exist."""
        with caplog.at_level(logging.WARNING):
            player = FillerAudioPlayer(fillers_dir)
        
        assert not player._filler_clips
        assert f"Fillers directory not found: {fillers_dir}" in caplog.text

    def test_initialization_no_wav_files_found(self, fillers_dir, caplog):
        """Verify a warning is logged if the directory contains no .wav files."""
        fillers_dir.mkdir()
        (fillers_dir / "readme.txt").touch()
        
        with caplog.at_level(logging.WARNING):
            player = FillerAudioPlayer(fillers_dir)
            
        assert not player._filler_clips
        assert f"No valid .wav files found in {fillers_dir}" in caplog.text

    def test_initialization_handles_corrupt_audio_file(self, fillers_dir, mock_soundfile, caplog):
        """Verify that a corrupted audio file is skipped and an error is logged."""
        # Arrange
        fillers_dir.mkdir()
        (fillers_dir / "good.wav").touch()
        bad_file = fillers_dir / "bad.wav"
        bad_file.touch()

        # Simulate sf.read raising an exception for the 'bad' file
        mock_soundfile.read.side_effect = [
            (np.array([1, 2]), 22050), # good.wav
            Exception("corrupted file") # bad.wav
        ]

        # Act
        with caplog.at_level(logging.ERROR):
            player = FillerAudioPlayer(fillers_dir)

        # Assert
        assert len(player._filler_clips) == 1 # Only the good one was loaded
        assert f"Failed to load audio file {bad_file}" in caplog.text
        assert "corrupted file" in caplog.text

    def test_play_random_starts_playback_thread(self, fillers_dir, mock_soundfile, mock_sounddevice):
        """Verify play_random starts a non-blocking thread."""
        # Arrange
        fillers_dir.mkdir()
        (fillers_dir / "test.wav").touch()
        mock_soundfile.read.return_value = (np.array([1, 2]), 22050)
        player = FillerAudioPlayer(fillers_dir)

        with patch('src.voice.fillers.threading.Thread') as mock_thread:
            # Act
            player.play_random()

            # Assert
            mock_thread.assert_called_once_with(
                target=player._play_audio,
                args=player._filler_clips[0],
                daemon=True
            )
            mock_thread.return_value.start.assert_called_once()
            
    def test_play_random_does_nothing_if_already_playing(self, fillers_dir, mock_soundfile):
        """Verify a new filler won't play if one is already in progress."""
        fillers_dir.mkdir()
        (fillers_dir / "test.wav").touch()
        mock_soundfile.read.return_value = (np.array([1, 2]), 22050)
        player = FillerAudioPlayer(fillers_dir)
        player.is_playing = True # Manually set state

        with patch('src.voice.fillers.threading.Thread') as mock_thread:
            player.play_random()
            mock_thread.assert_not_called()

    def test_play_random_does_nothing_if_no_clips_loaded(self, fillers_dir):
        """Verify play_random is a no-op when no fillers are available."""
        player = FillerAudioPlayer(fillers_dir) # Non-existent dir, so no clips
        
        with patch('src.voice.fillers.threading.Thread') as mock_thread:
            player.play_random()
            mock_thread.assert_not_called()

    def test_play_audio_lifecycle(self, mock_sounddevice):
        """Test the internal _play_audio method's state management and calls."""
        # Arrange
        player = FillerAudioPlayer(MagicMock()) # No need to load files
        test_data = np.array([1, 2, 3])
        test_samplerate = 16000

        # Run _play_audio in a thread to test its blocking behavior
        playback_thread = threading.Thread(
            target=player._play_audio, args=(test_data, test_samplerate)
        )
        
        # Act
        playback_thread.start()
        
        # Assert initial state
        assert player.is_playing is True
        mock_sounddevice.play.assert_called_once_with(test_data, test_samplerate)
        mock_sounddevice.wait.assert_called_once()
        
        # Unblock the thread and wait for it to finish
        mock_sounddevice.unblock_wait()
        playback_thread.join(timeout=1)

        # Assert final state
        assert not playback_thread.is_alive()
        assert player.is_playing is False


# --- Test Suite for Utility Function ---

@patch('src.voice.fillers.wavfile.write')
def test_create_placeholder_fillers(mock_wavfile_write, tmp_path):
    """Verify placeholder files are created correctly."""
    output_dir = tmp_path / "placeholders"
    
    create_placeholder_fillers(output_dir, count=2)
    
    assert output_dir.exists()
    assert mock_wavfile_write.call_count == 2
    mock_wavfile_write.assert_has_calls([
        call(output_dir / "filler_1.wav", 22050, unittest.mock.ANY),
        call(output_dir / "filler_2.wav", 22050, unittest.mock.ANY)
    ], any_order=True)

@patch('src.voice.fillers.wavfile.write')
def test_create_placeholder_skips_if_files_exist(mock_wavfile_write, tmp_path):
    """Verify placeholder creation is skipped if .wav files already exist."""
    output_dir = tmp_path / "placeholders"
    output_dir.mkdir()
    (output_dir / "existing.wav").touch()

    create_placeholder_fillers(output_dir)

    mock_wavfile_write.assert_not_called()

```

### `tests/test_tts.py`

This is the core suite, using advanced mocking and concurrency controls (`threading.Event`) to safely test the producer-consumer pattern, barge-in (`stop()`), and failure modes.

```python
# tests/test_tts.py

import queue
import threading
import logging
from unittest.mock import patch, MagicMock, call, ANY

import pytest
import numpy as np

# Mock heavy dependencies BEFORE the 'tts' module is imported.
# This prevents them from being loaded into memory.
mock_sounddevice = MagicMock()

# Setup a mock for the RawOutputStream context manager
mock_stream = MagicMock()
mock_sounddevice.RawOutputStream.return_value.__enter__.return_value = mock_stream

# Mock the TTS libraries
mock_coqui_tts_class = MagicMock()
mock_indextts_class = MagicMock()
mock_tts_instance = MagicMock()
mock_tts_instance.synthesizer.output_sample_rate = 24000
mock_coqui_tts_class.return_value.to.return_value = mock_tts_instance
mock_indextts_class.return_value = mock_tts_instance

modules_to_mock = {
    'sounddevice': mock_sounddevice,
    'indextts': mock_indextts_class,
    'TTS.api': MagicMock(TTS=mock_coqui_tts_class)
}

# Apply the patches to sys.modules
with patch.dict('sys.modules', modules_to_mock):
    from src.voice.tts import TextToSpeech, TTSEventEmitter, TTSState, STREAM_DONE

# --- Pytest Fixtures ---

@pytest.fixture(autouse=True)
def reset_mocks():
    """Fixture to reset all mocks before each test, ensuring isolation."""
    mock_sounddevice.reset_mock()
    mock_stream.reset_mock()
    mock_coqui_tts_class.reset_mock()
    mock_indextts_class.reset_mock()
    mock_tts_instance.reset_mock()

@pytest.fixture
def mock_emitter():
    """Provides a fresh mock for the TTSEventEmitter."""
    return MagicMock(spec=TTSEventEmitter)

@pytest.fixture
def tts_config():
    """Provides a standard TTS configuration dictionary."""
    return {'model_name': 'test/model', 'device': 'cuda'}

@pytest.fixture
def tts_instance(tts_config, mock_emitter):
    """Provides a fully initialized TextToSpeech instance with mocked dependencies."""
    return TextToSpeech(tts_config, mock_emitter)


# --- Test Suite: Initialization ---

def test_initialization_uses_indextts_by_default(tts_config, mock_emitter):
    """Verify that IndexTTS is prioritized if available."""
    TextToSpeech(tts_config, mock_emitter)
    mock_indextts_class.assert_called_once_with(model_name=tts_config["model_name"], device=tts_config["device"])
    mock_coqui_tts_class.assert_not_called()

@patch.dict('sys.modules', {'indextts': None})
def test_initialization_falls_back_to_coqui(tts_config, mock_emitter):
    """Verify fallback to Coqui TTS when IndexTTS import fails."""
    from src.voice.tts import TextToSpeech # Re-import to trigger fallback logic
    TextToSpeech(tts_config, mock_emitter)
    mock_coqui_tts_class.assert_called_once_with(model_name=tts_config["model_name"], progress_bar=False)
    mock_coqui_tts_class.return_value.to.assert_called_once_with(tts_config["device"])

@patch.dict('sys.modules', {'indextts': None, 'TTS.api': None})
def test_initialization_handles_no_tts_backend(tts_config, mock_emitter, caplog):
    """Verify graceful failure and logging when no TTS libraries are installed."""
    from src.voice.tts import TextToSpeech # Re-import
    with caplog.at_level(logging.CRITICAL):
        tts = TextToSpeech(tts_config, mock_emitter)
    assert tts._tts_model is None
    assert "Neither IndexTTS nor Coqui TTS are installed" in caplog.text

def test_speak_stream_returns_early_if_no_model(tts_config, mock_emitter, caplog):
    """Verify speak_stream does nothing if the model failed to load."""
    with patch.dict('sys.modules', {'indextts': None, 'TTS.api': None}):
        from src.voice.tts import TextToSpeech # Re-import
        tts = TextToSpeech(tts_config, mock_emitter)

        with caplog.at_level(logging.ERROR):
            tts.speak_stream(iter(["hello"]))
        
        assert "TTS model not loaded. Cannot speak." in caplog.text
        assert tts.state == TTSState.IDLE


# --- Test Suite: Core Functionality & Concurrency ---

def test_speak_stream_full_lifecycle(tts_instance, mock_emitter):
    """
    Test the complete producer-consumer flow with proper synchronization.
    This avoids flaky `time.sleep()` calls.
    """
    # Arrange
    text_input = ["This is the first sentence. ", "This is the second one."]
    audio_chunk_1 = (np.random.rand(100) * 32767).astype(np.int16).tobytes()
    audio_chunk_2 = (np.random.rand(100) * 32767).astype(np.int16).tobytes()
    mock_tts_instance.tts.side_effect = [
        np.frombuffer(audio_chunk_1, dtype=np.int16).astype(np.float32) / 32767.0,
        np.frombuffer(audio_chunk_2, dtype=np.int16).astype(np.float32) / 32767.0,
    ]
    
    # Use a threading.Event to synchronize the test with the playback loop
    consumer_finished = threading.Event()
    
    def speak_and_set_event():
        tts_instance.speak_stream(iter(text_input))
        consumer_finished.set()

    # Act
    speak_thread = threading.Thread(target=speak_and_set_event)
    speak_thread.start()
    
    # Assert
    # Wait for the consumer to finish (or timeout)
    assert consumer_finished.wait(timeout=2), "speak_stream did not finish in time"
    speak_thread.join()

    # Verify state and events
    assert tts_instance.state == TTSState.IDLE
    mock_emitter.emit.assert_has_calls([call("TTS_STARTED"), call("TTS_FINISHED")])

    # Verify producer calls
    mock_tts_instance.tts.assert_has_calls([
        call(text="This is the first sentence."),
        call(text="This is the second one.")
    ])
    
    # Verify consumer calls
    mock_stream.write.assert_has_calls([call(audio_chunk_1), call(audio_chunk_2)])
    assert mock_stream.write.call_count == 2


def test_sentence_buffering(tts_instance):
    """Verify that text chunks are correctly buffered into sentences."""
    text_input = ["Hello, my name ", "is Vesta. How ", "are you?"]
    consumer_finished = threading.Event()
    def run_speak():
        tts_instance.speak_stream(iter(text_input))
        consumer_finished.set()
        
    threading.Thread(target=run_speak).start()
    assert consumer_finished.wait(timeout=2)

    mock_tts_instance.tts.assert_has_calls([
        call(text="Hello, my name is Vesta."),
        call(text="How are you?")
    ])


# --- Test Suite: Stop (Barge-In) & State Management ---

def test_stop_halts_playback_and_synthesis(tts_instance, mock_emitter):
    """Verify stop() correctly interrupts both producer and consumer threads."""
    # Arrange
    text_input = ["A very long sentence that takes time. ", "Another sentence."]
    synthesis_started = threading.Event()
    
    def mock_synthesis(text):
        synthesis_started.set() # Signal that the producer is inside the synth call
        tts_instance._stop_event.wait(timeout=1) # Block until stop() is called
        return np.array([], dtype=np.float32)

    mock_tts_instance.tts.side_effect = mock_synthesis

    # Act
    speak_thread = threading.Thread(target=tts_instance.speak_stream, args=(iter(text_input),))
    speak_thread.start()
    
    assert synthesis_started.wait(timeout=1), "Synthesis thread never started"
    assert tts_instance.state == TTSState.SPEAKING
    
    tts_instance.stop()
    speak_thread.join(timeout=2)
    
    # Assert
    assert not speak_thread.is_alive()
    assert tts_instance.state == TTSState.IDLE
    
    # Critical checks for stop()
    mock_sounddevice.stop.assert_called_once()
    mock_emitter.emit.assert_called_once_with("TTS_STARTED") # TTS_FINISHED should NOT be called
    mock_tts_instance.tts.assert_called_once() # Should be interrupted before the second call
    assert tts_instance._synthesis_thread.join.called # Verify thread was joined


def test_speak_stream_ignored_if_already_speaking(tts_instance, caplog):
    """Verify new requests are ignored if TTS is not idle."""
    tts_instance.state = TTSState.SPEAKING
    with caplog.at_level(logging.WARNING):
        tts_instance.speak_stream(iter(["hello"]))
    
    assert "TTS is already in state TTSState.SPEAKING" in caplog.text
    assert mock_emitter.emit.call_count == 0


def test_stop_is_idempotent(tts_instance):
    """Verify calling stop() multiple times or when idle has no bad effects."""
    # From idle state
    tts_instance.stop()
    tts_instance.stop()
    mock_sounddevice.stop.assert_not_called()

    # From speaking state
    tts_instance.state = TTSState.SPEAKING
    tts_instance._synthesis_thread = MagicMock(is_alive=lambda: False) # mock thread
    tts_instance.stop()
    assert tts_instance.state == TTSState.IDLE
    mock_sounddevice.stop.assert_called_once()
    
    # Second call should do nothing
    tts_instance.stop()
    mock_sounddevice.stop.assert_called_once() # Count should not increase


# --- Test Suite: Error Handling & Cleanup ---

def test_synthesis_error_is_handled_gracefully(tts_instance, caplog):
    """Verify the producer continues if one synthesis call fails."""
    # Arrange
    text_input = ["Good sentence.", "Bad sentence.", "Another good one."]
    good_audio = np.array([0.1, 0.2], dtype=np.float32)
    mock_tts_instance.tts.side_effect = [
        good_audio,
        Exception("TTS model failed!"),
        good_audio
    ]

    consumer_finished = threading.Event()
    def run_speak():
        tts_instance.speak_stream(iter(text_input))
        consumer_finished.set()
        
    # Act
    threading.Thread(target=run_speak).start()
    assert consumer_finished.wait(timeout=2)

    # Assert
    assert mock_tts_instance.tts.call_count == 3
    assert mock_stream.write.call_count == 2 # Only two writes should succeed
    assert "Failed to synthesize audio for text: 'Bad sentence.'" in caplog.text
    assert "TTS model failed!" in caplog.text


def test_playback_stream_error_cleans_up_state(tts_instance, mock_emitter):
    """Verify that an error in RawOutputStream properly cleans up resources."""
    # Arrange
    text_input = ["This will fail."]
    mock_sounddevice.RawOutputStream.side_effect = RuntimeError("Audio device not found")

    # Act
    tts_instance.speak_stream(iter(text_input))

    # Assert
    assert tts_instance.state == TTSState.IDLE
    # TTS_STARTED is emitted, but the `finally` block for TTS_FINISHED is reached
    # after the state has already been reset, so it's not emitted.
    mock_emitter.emit.assert_has_calls([call("TTS_STARTED"), call("TTS_FINISHED")])
    assert tts_instance._synthesis_thread.is_alive() is False

```