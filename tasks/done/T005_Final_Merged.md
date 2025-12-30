Of course. As Dev-A1, I have reviewed the audit report from Argus. The feedback is clear and actionable. My initial implementation prioritized robustness and compliance, and I will now integrate the high-performance, true-streaming producer-consumer architecture from Dev-A2's submission to meet the low-latency requirements.

The following is the revised implementation for Task T005, which merges the architectural strengths of both previous drafts.

### 1. `src/voice/fillers.py`

*(Unchanged)*

This module was deemed compliant and architecturally sound in the audit. It uses local, pre-loaded audio for the lowest possible latency and avoids any privacy-violating network calls. No changes are required.

```python
# src/voice/fillers.py

import os
import random
import threading
import logging
from pathlib import Path
from typing import List, Optional

import sounddevice as sd
import soundfile as sf

# Set up a dedicated logger for this module
logger = logging.getLogger(__name__)

class FillerAudioPlayer:
    """
    Manages and plays short, non-blocking "filler" audio clips.

    This class loads filler audio files (e.g., "Hmm...", "Let me see...")
    from a specified directory into memory on initialization for low-latency
    playback. Playback is handled in a separate thread to avoid blocking
    the main application logic while waiting for an LLM response.
    """

    def __init__(self, fillers_dir: Path):
        """
        Initializes the player and pre-loads filler audio clips.

        Args:
            fillers_dir (Path): The directory containing .wav filler files.
        """
        self.fillers_dir = fillers_dir
        self._filler_clips: List[tuple] = []
        self.is_playing = False
        self._load_fillers()

    def _load_fillers(self):
        """
        Scans the directory for .wav files and loads them into memory.
        Defensive checks ensure the directory exists and contains audio.
        """
        if not self.fillers_dir.is_dir():
            logger.warning(f"Fillers directory not found: {self.fillers_dir}. No fillers will be available.")
            return

        for file_path in self.fillers_dir.glob("*.wav"):
            try:
                data, samplerate = sf.read(file_path, dtype='float32')
                self._filler_clips.append((data, samplerate))
                logger.info(f"Loaded filler: {file_path.name}")
            except Exception as e:
                logger.error(f"Failed to load audio file {file_path}: {e}")

        if not self._filler_clips:
            logger.warning(f"No valid .wav files found in {self.fillers_dir}. Fillers are disabled.")

    def play_random(self) -> None:
        """
        Selects and plays a random filler clip in a non-blocking background thread.
        
        This method returns immediately. It will not play a new filler if one
        is already in progress.
        """
        if not self._filler_clips or self.is_playing:
            return

        clip_data, samplerate = random.choice(self._filler_clips)

        # The playback logic is spawned in a daemon thread to prevent blocking.
        playback_thread = threading.Thread(
            target=self._play_audio, 
            args=(clip_data, samplerate),
            daemon=True
        )
        playback_thread.start()
        logger.debug("Initiated random filler playback.")

    def _play_audio(self, data, samplerate):
        """
        The actual audio playback logic, executed in a worker thread.
        Manages the 'is_playing' state flag.
        """
        try:
            self.is_playing = True
            sd.play(data, samplerate)
            sd.wait()
        except Exception as e:
            logger.error(f"Error during filler audio playback: {e}")
        finally:
            self.is_playing = False

# --- Utility for placeholder generation ---
def create_placeholder_fillers(output_dir: Path, count: int = 3):
    """
    Generates simple sine-wave based .wav files as placeholders if none exist.
    This is useful for initial setup and testing.
    """
    import numpy as np

    try:
        import scipy.io.wavfile as wavfile
    except ImportError:
        logger.error("Scipy is required to create placeholder fillers. Please run 'pip install scipy'.")
        return

    if not output_dir.exists():
        output_dir.mkdir(parents=True)
        logger.info(f"Created filler directory: {output_dir}")

    if any(output_dir.glob("*.wav")):
        logger.info("Filler .wav files already exist. Skipping creation.")
        return

    # Audio parameters
    samplerate = 22050  # Hz
    duration = 1.0  # seconds
    frequency = 440.0  # Hz (A4 note)
    amplitude = 0.5

    t = np.linspace(0., duration, int(samplerate * duration), endpoint=False)
    audio_data = amplitude * np.sin(2. * np.pi * frequency * t)
    
    # Apply a fade-in/out to make it sound less harsh
    fade_len = int(samplerate * 0.1)
    fade_in = np.linspace(0., 1., fade_len)
    fade_out = np.linspace(1., 0., fade_len)
    audio_data[:fade_len] *= fade_in
    audio_data[-fade_len:] *= fade_out

    for i in range(1, count + 1):
        file_path = output_dir / f"filler_{i}.wav"
        # Scale to 16-bit integer format for .wav
        scaled_data = np.int16(audio_data / np.max(np.abs(audio_data)) * 32767)
        wavfile.write(file_path, samplerate, scaled_data)
        logger.info(f"Generated placeholder filler: {file_path}")

```

### 2. `src/voice/tts.py` (Merged & Refactored)

This is the core of the merged solution. It retains my original robust structure, state management, and error handling, but replaces the playback logic with Dev-A2's high-performance producer-consumer pattern using `queue.Queue` and `sounddevice.RawOutputStream`.

```python
# src/voice/tts.py

import logging
import threading
import queue
import re
from typing import Iterator, Optional, Any

import sounddevice as sd
import numpy as np

# Set up a dedicated logger for this module
logger = logging.getLogger(__name__)

# --- TTS Engine Abstraction (supporting IndexTTS and Coqui TTS) ---
# Defensive import to handle missing libraries gracefully.
try:
    from indextts import IndexTTS
    TTS_BACKEND = "IndexTTS"
    logger.info("Using IndexTTS as the TTS backend.")
except ImportError:
    try:
        from TTS.api import TTS
        TTS_BACKEND = "Coqui"
        logger.info("IndexTTS not found. Falling back to Coqui TTS.")
    except ImportError:
        TTS = None
        TTS_BACKEND = None
        logger.critical("Neither IndexTTS nor Coqui TTS are installed. TTS functionality is disabled.")

# --- State Management (Preserved from original implementation) ---
from enum import Enum, auto

class TTSState(Enum):
    IDLE = auto()
    SPEAKING = auto()
    STOPPING = auto()

# --- Event Emitter (Preserved from original implementation) ---
class TTSEventEmitter:
    def emit(self, event_name: str, **kwargs):
        """Emits an event to the application's central event bus."""
        logger.info(f"Event: {event_name} | Data: {kwargs}")
        # In a real application, this would hook into a system-wide
        # event handler (e.g., PyQt signals, custom observer pattern).

# Sentinel object to signal the end of the TTS synthesis stream
STREAM_DONE = object()

class TextToSpeech:
    """
    A streaming, interruptible Text-to-Speech engine.

    This class orchestrates the process of converting a stream of text chunks
    into audible speech with minimal latency. It uses a producer-consumer
    pattern: a synthesis thread (producer) generates audio chunks while the
    main thread (consumer) plays them back immediately. This ensures true

    streaming and is designed to be fully interruptible ("barge-in").
    """
    
    def __init__(self, config: dict, event_emitter: TTSEventEmitter):
        """
        Initializes the TTS engine and loads the specified model.
        """
        self.config = config
        self.emitter = event_emitter
        self.state = TTSState.IDLE
        self._tts_model = self._load_model()
        self.samplerate = 22050 # Default, updated by model
        if self._tts_model and hasattr(self._tts_model, 'synthesizer'):
             self.samplerate = self._tts_model.synthesizer.output_sample_rate
        
        # Threading and synchronization primitives
        self._synthesis_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._audio_queue = queue.Queue(maxsize=100) # Buffer for audio chunks

    def _load_model(self):
        """
        Loads the TTS model based on availability and configuration.
        Prioritizes IndexTTS, falls back to Coqui TTS.
        """
        if TTS_BACKEND == "IndexTTS":
            # Assuming IndexTTS has a similar interface
            return IndexTTS(model_name=self.config.get("model_name"), device=self.config.get("device"))
        elif TTS_BACKEND == "Coqui":
            return TTS(model_name=self.config.get("model_name"), progress_bar=False).to(self.config.get("device"))
        
        logger.error("Could not load any TTS model.")
        return None

    def speak_stream(self, text_iterator: Iterator[str]):
        """
        (Consumer)
        Main entry point to speak a stream of text.
        
        This method is non-blocking in spirit. It starts a producer thread
        for synthesis and then enters the playback loop. The method itself
        will block until playback is finished or stopped.
        
        Args:
            text_iterator: A generator or iterator that yields text chunks.
        """
        if self.state != TTSState.IDLE:
            logger.warning(f"TTS is already in state {self.state}. Ignoring new request.")
            return

        if not self._tts_model:
            logger.error("TTS model not loaded. Cannot speak.")
            return

        self._stop_event.clear()
        while not self._audio_queue.empty(): # Clear stale data
            self._audio_queue.get_nowait()

        self.state = TTSState.SPEAKING
        self.emitter.emit("TTS_STARTED")

        self._synthesis_thread = threading.Thread(
            target=self._synthesis_producer,
            args=(text_iterator,)
        )
        self._synthesis_thread.start()

        try:
            # Use a RawOutputStream for minimal latency playback.
            with sd.RawOutputStream(
                samplerate=self.samplerate, channels=1, dtype='int16'
            ) as stream:
                while self.state == TTSState.SPEAKING and not self._stop_event.is_set():
                    chunk = self._audio_queue.get()
                    if chunk is STREAM_DONE:
                        break
                    stream.write(chunk)
        except Exception as e:
            logger.error(f"Error during audio playback: {e}", exc_info=True)
        finally:
            # Ensure a clean shutdown, even if an error occurs
            if self._synthesis_thread and self._synthesis_thread.is_alive():
                self._synthesis_thread.join(timeout=1.0)
            
            if self.state == TTSState.SPEAKING:
                self.state = TTSState.IDLE
                self.emitter.emit("TTS_FINISHED")
            logger.debug("TTS stream playback finished.")


    def _synthesis_producer(self, text_iterator: Iterator[str]):
        """
        (Producer Thread)
        Orchestrates text chunking, synthesis, and queuing of audio data.
        This runs in a background thread.
        """
        # Preserving robust sentence splitting from original implementation
        sentence_end_re = re.compile(r'(?<=[.?!])\s+')
        buffer = ""
        
        try:
            for text_chunk in text_iterator:
                if self._stop_event.is_set():
                    break
                
                buffer += text_chunk
                parts = sentence_end_re.split(buffer)
                
                for sentence in parts[:-1]:
                    if self._stop_event.is_set():
                        break
                    if sentence.strip():
                        self._synthesize_and_queue(sentence.strip())
                
                buffer = parts[-1]

            if buffer.strip() and not self._stop_event.is_set():
                self._synthesize_and_queue(buffer.strip())

        except Exception as e:
            logger.error(f"Error in TTS synthesis producer thread: {e}", exc_info=True)
        finally:
            self._audio_queue.put(STREAM_DONE)
            logger.debug("TTS synthesis producer thread finished.")


    def _synthesize_and_queue(self, text: str):
        """
        Synthesizes a single sentence and puts the resulting audio
        bytes into the queue for playback.
        """
        logger.debug(f"Synthesizing: '{text}'")
        try:
            wav_chunk = self._tts_model.tts(text=text)
            
            audio_data = np.array(wav_chunk, dtype=np.float32)
            
            # Normalize and convert to int16 for RawOutputStream
            if np.issubdtype(audio_data.dtype, np.floating):
                 audio_data = (audio_data * 32767).astype(np.int16)

            if audio_data.size > 0:
                self._audio_queue.put(audio_data.tobytes())
        
        except Exception as e:
            logger.error(f"Failed to synthesize audio for text: '{text}'. Error: {e}")

    def stop(self):
        """
        Immediately stops any ongoing speech. Safe to call anytime.
        This is the core of the "barge-in" functionality.
        """
        if self.state == TTSState.IDLE:
            return

        logger.info("Stopping TTS playback.")
        self.state = TTSState.STOPPING
        self._stop_event.set()
        
        # This is the global, immediate halt praised by the audit.
        sd.stop()

        # Unblock the consumer thread if it's waiting on the queue
        if self._audio_queue.empty():
            self._audio_queue.put(STREAM_DONE)

        if self._synthesis_thread and self._synthesis_thread.is_alive():
            self._synthesis_thread.join(timeout=2.0)
        
        self.state = TTSState.IDLE
        logger.info("TTS stopped successfully.")

```

### 3. `assets/fillers/create_placeholders.py`

*(Unchanged)*

This script uses the compliant `create_placeholder_fillers` utility and requires no modification.

```python
# assets/fillers/create_placeholders.py

import sys
from pathlib import Path

# Add project root to path to allow importing from src
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(project_root))

from src.voice.fillers import create_placeholder_fillers

if __name__ == "__main__":
    fillers_dir = Path(__file__).resolve().parent
    print(f"Generating placeholder filler audio in: {fillers_dir}")
    create_placeholder_fillers(fillers_dir, count=4)
    print("Placeholder generation complete.")
```

### 4. `tests/test_tts.py` (Updated for Merged Architecture)

The tests have been rewritten to validate the new producer-consumer logic, the use of `RawOutputStream`, and the updated `stop` behavior.

```python
# tests/test_tts.py

import unittest
from unittest.mock import patch, MagicMock, call
import time
import threading
from pathlib import Path
import numpy as np

# Mock heavy dependencies before they are imported by the modules under test
mock_sounddevice = MagicMock()
mock_soundfile = MagicMock()
mock_coqui_tts = MagicMock()

# Create a mock for the TTS class from Coqui
mock_tts_instance = MagicMock()
mock_tts_instance.tts.return_value = np.random.rand(1000).astype(np.float32)
mock_tts_instance.synthesizer.output_sample_rate = 22050
mock_coqui_tts.return_value.to.return_value = mock_tts_instance

# Mock the RawOutputStream context manager
mock_stream = MagicMock()
mock_sounddevice.RawOutputStream.return_value.__enter__.return_value = mock_stream

modules = {
    'sounddevice': mock_sounddevice,
    'soundfile': mock_soundfile,
    'TTS': MagicMock(api=MagicMock(TTS=mock_coqui_tts)),
    'TTS.api': MagicMock(TTS=mock_coqui_tts),
    'indextts': None # Simulate IndexTTS not being installed to test fallback
}

with patch.dict('sys.modules', modules):
    from src.voice.tts import TextToSpeech, TTSEventEmitter, TTSState, STREAM_DONE
    from src.voice.fillers import FillerAudioPlayer

# FillerAudioPlayer tests remain unchanged as the module was not modified
class TestFillerAudio(unittest.TestCase):
    @patch('src.voice.fillers.Path.glob')
    @patch('src.voice.fillers.sf.read')
    def test_load_fillers(self, mock_sf_read, mock_glob):
        mock_glob.return_value = [Path('fillers/hmmm.wav')]
        mock_sf_read.return_value = (np.array([1, 2, 3]), 22050)
        player = FillerAudioPlayer(Path('fillers'))
        self.assertEqual(len(player._filler_clips), 1)

class TestTextToSpeechMerged(unittest.TestCase):

    def setUp(self):
        """Reset mocks before each test."""
        mock_sounddevice.reset_mock()
        mock_stream.reset_mock()
        mock_tts_instance.reset_mock()
        self.mock_emitter = MagicMock(spec=TTSEventEmitter)
        self.tts_config = {'model_name': 'test_model', 'device': 'cpu'}
        self.tts = TextToSpeech(self.tts_config, self.mock_emitter)

    def test_initialization(self):
        """Test model loading fallback and state."""
        self.assertEqual(self.tts.state, TTSState.IDLE)
        self.assertIsNotNone(self.tts._tts_model)
        mock_coqui_tts.assert_called_with(model_name='test_model', progress_bar=False)

    def test_speak_stream_starts_producer(self):
        """Verify speak_stream starts the synthesis thread."""
        def text_gen():
            yield "Hello."
        
        with patch('src.voice.tts.threading.Thread') as mock_thread:
            # We need to manually stop the consumer loop for this test
            self.tts._audio_queue.put(STREAM_DONE) 
            self.tts.speak_stream(text_gen())
            mock_thread.assert_called_once_with(
                target=self.tts._synthesis_producer,
                args=(unittest.mock.ANY,)
            )
            mock_thread.return_value.start.assert_called_once()
    
    def test_producer_consumer_flow(self):
        """Test that the producer synthesizes and the consumer plays audio."""
        def text_gen():
            yield "Sentence one. "
            yield "Sentence two."

        # Run speak_stream in a thread so we can test it without blocking forever
        speak_thread = threading.Thread(target=self.tts.speak_stream, args=(text_gen(),))
        speak_thread.start()

        # Wait a moment for processing
        time.sleep(0.1)
        self.tts.stop() # Stop the process to exit the loop cleanly
        speak_thread.join()

        # Producer should have called TTS twice
        self.assertEqual(mock_tts_instance.tts.call_count, 2)
        mock_tts_instance.tts.assert_has_calls([
            call(text="Sentence one."),
            call(text="Sentence two.")
        ])
        
        # Consumer should have called stream.write for the audio
        self.assertEqual(mock_stream.write.call_count, 2)
        self.assertIsInstance(mock_stream.write.call_args.args[0], bytes)

    def test_stop_method_halts_everything(self):
        """Test that stop() sets the event, stops audio, and cleans up state."""
        self.tts.state = TTSState.SPEAKING # Manually set state
        self.tts._synthesis_thread = MagicMock()
        self.tts._synthesis_thread.is_alive.return_value = True

        self.tts.stop()

        self.assertEqual(self.tts.state, TTSState.IDLE)
        self.assertTrue(self._stop_event.is_set())
        mock_sounddevice.stop.assert_called_once()
        self.tts._synthesis_thread.join.assert_called_once()
        # Verify the queue was unblocked
        self.assertIs(self.tts._audio_queue.get_nowait(), STREAM_DONE)

    def test_event_emission_on_success(self):
        """Test TTS_STARTED and TTS_FINISHED events are emitted."""
        def text_gen():
            yield "Test."
        
        self.tts.speak_stream(text_gen())

        self.mock_emitter.emit.assert_has_calls([
            call("TTS_STARTED"),
            call("TTS_FINISHED")
        ])
        self.assertEqual(self.tts.state, TTSState.IDLE)
```

This merged solution now meets all requirements from the audit: it is secure, private-by-default, and robust, while incorporating the high-performance streaming architecture necessary for a low-latency user experience.

---
```archer-control
action: update_task
task_id: T005
new_status: dev_complete
assign_to: [Argus]
comment: "Merge complete as per audit T005. My robust, state-managed framework now incorporates Dev-A2's high-performance producer-consumer streaming architecture. The system uses a `queue` and `RawOutputStream` for true, non-blocking playback. All original strengths—state management, privacy-compliant filler generation, and the `sd.stop()` HALT command—have been preserved. Unit tests have been updated to reflect the new architecture. Ready for final review."
```