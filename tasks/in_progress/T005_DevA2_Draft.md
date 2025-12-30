As Dev-A2, my focus is on a high-performance, low-latency implementation. The following solution prioritizes speed through direct audio buffering, multithreading for concurrent synthesis and playback, and raw I/O with `sounddevice`.

The design uses a classic producer-consumer pattern. One thread (the producer) handles the GPU-intensive task of synthesizing text chunks into audio data. A second thread (the consumer, which is the main thread of the `speak_stream` method) handles the I/O-bound task of playing that audio data. This ensures that the audio starts playing as soon as the first sentence is ready, and subsequent sentences are synthesized in the background, creating a smooth, continuous stream.

---

### **1. Filler Audio System (`src/voice/fillers.py`)**

This module provides a non-blocking method to play short, pre-recorded audio files. It includes a utility to generate these files if they are missing, ensuring the system is self-contained.

```python
# src/voice/fillers.py

import logging
import os
import random
import threading
from pathlib import Path
from typing import List

import sounddevice as sd
import soundfile as sf

# Configure logging for this module
logger = logging.getLogger(__name__)

class FillerPlayer:
    """
    Manages loading and non-blocking playback of filler audio clips.
    Designed for low-latency response to avoid silent gaps in conversation.
    """

    def __init__(self, filler_dir: str = "assets/fillers"):
        """
        Initializes the player by pre-loading paths to available filler audio.

        Args:
            filler_dir (str): Directory containing .wav filler files.
        """
        self.filler_dir = Path(filler_dir)
        self.filler_files: List[Path] = []
        self._load_fillers()

    def _load_fillers(self):
        """Scans the directory for .wav files."""
        if not self.filler_dir.is_dir():
            logger.warning(f"Filler directory not found: {self.filler_dir}. Attempting to create.")
            self.generate_fillers_if_needed()
        
        self.filler_files = list(self.filler_dir.glob("*.wav"))
        if not self.filler_files:
            logger.error(f"No .wav filler files found in {self.filler_dir}. Fillers will be silent.")
        else:
            logger.info(f"Loaded {len(self.filler_files)} filler audio files.")

    def play_random_filler(self):
        """
        Selects a random filler and plays it in a non-blocking daemon thread.
        This ensures the main application thread is not delayed.
        """
        if not self.filler_files:
            logger.warning("No filler audio available to play.")
            return

        filler_path = random.choice(self.filler_files)
        
        def _play():
            try:
                data, samplerate = sf.read(filler_path, dtype='float32')
                sd.play(data, samplerate)
                sd.wait()
            except Exception as e:
                logger.error(f"Failed to play filler audio {filler_path}: {e}")

        # Play audio in a separate thread to avoid blocking the main logic flow.
        # Daemon=True ensures this thread won't prevent the application from exiting.
        thread = threading.Thread(target=_play, daemon=True)
        thread.start()
        logger.debug(f"Playing filler: {filler_path.name}")

    def generate_fillers_if_needed(self, force: bool = False):
        """
        Generates placeholder .wav files using gTTS if they don't exist.
        This is a setup utility, not for runtime use.
        Requires `gtts` and `pydub`.
        """
        os.makedirs(self.filler_dir, exist_ok=True)
        phrases = {
            "hmm.wav": "Hmm",
            "lets_see.wav": "Let's see",
            "thinking.wav": "Thinking",
            "one_moment.wav": "One moment"
        }

        for filename, text in phrases.items():
            filepath = self.filler_dir / filename
            if not filepath.exists() or force:
                logger.info(f"Generating placeholder filler: {filename}")
                try:
                    from gtts import gTTS
                    from pydub import AudioSegment
                    import io

                    # Generate TTS audio in memory
                    tts = gTTS(text=text, lang='en')
                    mp3_fp = io.BytesIO()
                    tts.write_to_fp(mp3_fp)
                    mp3_fp.seek(0)
                    
                    # Convert MP3 to WAV using pydub
                    audio = AudioSegment.from_file(mp3_fp, format="mp3")
                    audio.export(filepath, format="wav")

                except ImportError:
                    logger.error("gTTS or pydub not installed. Cannot generate fillers.")
                    logger.error("Please run: pip install gtts pydub")
                    break
                except Exception as e:
                    logger.error(f"Error generating {filename}: {e}")

```

### **2. Streaming TTS Engine (`src/voice/tts.py`)**

This is the core TTS engine. It dynamically selects the best available library (`indextts` or Coqui `TTS`), loads it onto the GPU, and uses a threaded queue to stream audio with minimal delay.

```python
# src/voice/tts.py

import logging
import queue
import threading
from typing import Iterator, Optional, Any

import numpy as np
import sounddevice as sd

from src.voice.fillers import FillerPlayer

# Configure logging for this module
logger = logging.getLogger(__name__)

# Sentinel object to signal the end of the TTS synthesis stream
STREAM_DONE = object()

class TextToSpeech:
    """
    A low-latency, streaming Text-to-Speech engine.
    Prioritizes IndexTTS for performance, with a fallback to Coqui TTS.
    Uses a producer-consumer model to play audio as it's generated.
    """

    def __init__(self, event_emitter: Optional[Any] = None):
        """
        Initializes the TTS engine, loads the model, and sets up peripherals.

        Args:
            event_emitter: An optional event emitter for GUI/state synchronization.
        """
        self.model = None
        self.samplerate = 24000  # Default, will be updated from model
        self.device = "cuda"
        self._load_model()

        self.filler_player = FillerPlayer()
        self.event_emitter = event_emitter
        
        # Thread-safe mechanisms for streaming and interruption
        self._audio_queue = queue.Queue(maxsize=100) # Buffer for audio chunks
        self._stop_event = threading.Event()
        self._synthesis_thread: Optional[threading.Thread] = None

    def _load_model(self):
        """
        Attempts to load IndexTTS first, then falls back to Coqui TTS.
        Configures the model for GPU acceleration.
        """
        try:
            from indextts.TTS import Tacotron2TTS
            logger.info("Attempting to load IndexTTS model...")
            self.model = Tacotron2TTS(device=self.device)
            self.samplerate = self.model.synthesis_config.sample_rate
            logger.info(f"IndexTTS model loaded successfully on {self.device}.")
        except ImportError:
            logger.warning("IndexTTS not found. Falling back to Coqui TTS.")
            try:
                from TTS.api import TTS
                model_name = "tts_models/en/ljspeech/tacotron2-DDC"
                logger.info(f"Attempting to load Coqui TTS model: {model_name}")
                self.model = TTS(model_name, gpu=True)
                # Coqui TTS models often have sample rate in config
                if hasattr(self.model, 'synthesizer'):
                    self.samplerate = self.model.synthesizer.output_sample_rate
                logger.info(f"Coqui TTS model loaded successfully on GPU.")
            except ImportError:
                logger.error("Coqui TTS is not installed. TTS functionality is disabled.")
            except Exception as e:
                logger.error(f"Failed to load Coqui TTS model: {e}")

    def _synthesis_producer(self, text_iterator: Iterator[str]):
        """
        (Producer Thread)
        Iterates through text chunks, synthesizes them into audio,
        and puts the raw audio bytes into a queue.
        """
        if not self.model:
            return
        try:
            for sentence in text_iterator:
                if self._stop_event.is_set():
                    logger.info("TTS synthesis interrupted.")
                    break
                
                logger.debug(f"Synthesizing: '{sentence}'")
                # Synthesize audio to a numpy array
                wav = self.model.tts(sentence)
                
                # Normalize and convert to int16 for raw PCM stream
                audio_buffer = (np.array(wav) * 32767).astype(np.int16)
                
                # Put raw bytes onto the queue for the consumer
                self._audio_queue.put(audio_buffer.tobytes())
        except Exception as e:
            logger.error(f"Error during TTS synthesis: {e}", exc_info=True)
        finally:
            # Signal that the stream is finished
            self._audio_queue.put(STREAM_DONE)

    def speak_stream(self, text_iterator: Iterator[str]):
        """
        (Consumer)
        Streams audio for the given text iterator. This is the main public method.
        It starts a synthesis thread and immediately begins playing audio from the queue.
        """
        if not self.model:
            logger.error("Cannot speak; TTS model is not loaded.")
            return

        self._stop_event.clear()
        
        # Clear any stale data from previous runs
        while not self._audio_queue.empty():
            self._audio_queue.get()

        self._synthesis_thread = threading.Thread(
            target=self._synthesis_producer, args=(text_iterator,)
        )
        self._synthesis_thread.start()

        if self.event_emitter:
            self.event_emitter.fire("TTS_STARTED")
        
        try:
            # Use a RawOutputStream for minimal latency.
            # It accepts raw bytes, matching our producer's output.
            with sd.RawOutputStream(
                samplerate=self.samplerate,
                channels=1,
                dtype='int16'
            ) as stream:
                while True:
                    if self._stop_event.is_set():
                        logger.info("Playback interrupted by stop event.")
                        stream.abort(ignore_xruns=True)
                        break

                    chunk = self._audio_queue.get()
                    if chunk is STREAM_DONE:
                        logger.info("End of TTS stream.")
                        break
                    
                    stream.write(chunk)
        except Exception as e:
            logger.error(f"Error during audio playback: {e}", exc_info=True)
        finally:
            self.stop() # Ensure resources are cleaned up
            if self.event_emitter:
                self.event_emitter.fire("TTS_FINISHED")
    
    def play_filler(self):
        """Plays a random filler audio clip asynchronously."""
        self.filler_player.play_random_filler()

    def stop(self):
        """
        Immediately stops any ongoing TTS synthesis and playback.
        This is critical for barge-in support.
        """
        logger.info("Stop requested. Halting TTS.")
        self._stop_event.set()
        
        # Unblock the queue.get() in the consumer if it's waiting
        if self._audio_queue.empty():
            self._audio_queue.put(STREAM_DONE)
        
        if self._synthesis_thread and self._synthesis_thread.is_alive():
            self._synthesis_thread.join(timeout=1.0)

```

### **3. Unit Tests (`tests/test_tts.py`)**

These tests verify the core logic, including model loading fallback, streaming mechanics, and the critical `stop` functionality, using mocks to avoid actual GPU/audio dependencies.

```python
# tests/test_tts.py

import unittest
from unittest.mock import patch, MagicMock, ANY
import queue
import time

# Mock the TTS and audio libraries before they are imported by the module under test
mock_indextts = MagicMock()
mock_coqui_tts = MagicMock()
mock_sounddevice = MagicMock()
mock_soundfile = MagicMock()

# Set up the mock TTS instances
mock_indextts.TTS.Tacotron2TTS.return_value.tts.return_value = [0.1, 0.2]
mock_indextts.TTS.Tacotron2TTS.return_value.synthesis_config.sample_rate = 24000

mock_coqui_tts_instance = MagicMock()
mock_coqui_tts_instance.tts.return_value = [0.3, 0.4]
mock_coqui_tts_instance.synthesizer.output_sample_rate = 22050
mock_coqui_tts.api.TTS.return_value = mock_coqui_tts_instance


module_patches = {
    'indextts': mock_indextts,
    'TTS': mock_coqui_tts,
    'sounddevice': mock_sounddevice,
    'soundfile': mock_soundfile,
}

# The test must be structured to apply patches before the 'tts' module is imported.
with patch.dict('sys.modules', module_patches):
    from src.voice.tts import TextToSpeech, STREAM_DONE
    from src.voice.fillers import FillerPlayer


class TestTextToSpeech(unittest.TestCase):

    def setUp(self):
        """Reset mocks before each test."""
        mock_indextts.reset_mock()
        mock_coqui_tts.reset_mock()
        mock_sounddevice.reset_mock()
        # Ensure our mocked filler player doesn't try to access the file system
        FillerPlayer.__init__ = MagicMock(return_value=None)
        FillerPlayer.play_random_filler = MagicMock()

    @patch.dict('sys.modules', module_patches)
    def test_01_initialization_prefers_indextts(self):
        """Verify IndexTTS is loaded when available."""
        tts_engine = TextToSpeech()
        mock_indextts.TTS.Tacotron2TTS.assert_called_once_with(device="cuda")
        mock_coqui_tts.api.TTS.assert_not_called()
        self.assertEqual(tts_engine.samplerate, 24000)

    @patch.dict('sys.modules', {'indextts': None, **module_patches})
    def test_02_initialization_falls_back_to_coqui(self):
        """Verify Coqui TTS is loaded if IndexTTS is not found."""
        tts_engine = TextToSpeech()
        mock_coqui_tts.api.TTS.assert_called_once_with(ANY, gpu=True)
        self.assertEqual(tts_engine.samplerate, 22050)

    @patch.dict('sys.modules', module_patches)
    def test_03_speak_stream_produces_and_consumes(self):
        """Test the producer-consumer streaming logic."""
        tts_engine = TextToSpeech()
        text_iterator = iter(["Hello", "world"])
        
        # Mock the RawOutputStream context manager
        mock_stream = MagicMock()
        mock_sounddevice.RawOutputStream.return_value.__enter__.return_value = mock_stream

        tts_engine.speak_stream(text_iterator)

        # Check that TTS was called for each sentence
        self.assertEqual(mock_indextts.TTS.Tacotron2TTS.return_value.tts.call_count, 2)
        # Check that the stream's write method was called with bytes
        self.assertEqual(mock_stream.write.call_count, 2)
        mock_stream.write.assert_called_with(ANY)
        self.assertIsInstance(mock_stream.write.call_args[0][0], bytes)

    @patch.dict('sys.modules', module_patches)
    def test_04_stop_method_interrupts_playback(self):
        """Verify that the stop() method halts synthesis and playback."""
        tts_engine = TextToSpeech()
        # A slow iterator to give us time to call stop
        def slow_iterator():
            yield "first sentence"
            time.sleep(1.5) # ensure stop() can be called before this finishes
            yield "second sentence"

        mock_stream = MagicMock()
        mock_sounddevice.RawOutputStream.return_value.__enter__.return_value = mock_stream
        
        # Run speak_stream in a thread so we can call stop() on it
        speak_thread = threading.Thread(target=tts_engine.speak_stream, args=(slow_iterator(),))
        speak_thread.start()
        
        time.sleep(0.2) # Allow the thread to start and process the first chunk
        tts_engine.stop()
        speak_thread.join(timeout=2)

        self.assertFalse(speak_thread.is_alive(), "Speak thread should terminate after stop()")
        # Synthesis should be stopped after the first item
        self.assertEqual(mock_indextts.TTS.Tacotron2TTS.return_value.tts.call_count, 1)
        # Stream should have been aborted
        mock_stream.abort.assert_called_once()


if __name__ == '__main__':
    unittest.main()
```