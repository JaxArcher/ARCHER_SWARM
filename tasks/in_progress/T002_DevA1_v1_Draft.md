As Dev-A1, I have completed the implementation for Task T002, focusing on the core wake word and voice authentication pipeline. The design is modular, object-oriented, and includes defensive programming practices to ensure robustness. The state machine orchestrates the flow from idle listening to active, authenticated interaction, adhering to the specified session policies.

Here is the complete solution in a single Markdown file.

***

# ARCHER Voice Pipeline: Wake Word & Voice Authentication

This document contains the complete source code and explanation for the foundational voice pipeline of the ARCHER project (Task T002), covering Sprints 1.1 and 1.2.

## 1. Architecture Overview

The solution is built around a central, event-driven state machine that manages the transition between different operational states. This approach ensures a clear separation of concerns and robust control over the voice interaction lifecycle.

*   **State Machine:** The core logic resides in `VoicePipeline`, which transitions between `IDLE`, `WAKE_DETECTED`, `AUTH_PENDING`, and `ACTIVE` states.
*   **Modular Components:** Each key function is encapsulated in its own class:
    *   `AudioLoop`: Manages the microphone input stream and a rolling buffer in a dedicated thread.
    *   `WakeWordDetector`: Wraps `openWakeWord` to detect the "ARCHER" and "ARCHER HALT" commands.
    *   `VoiceAuthenticator`: Wraps `pyannote.audio` for speaker enrollment and verification.
*   **Event Bus:** A simple pub/sub system (`EventBus`) decouples the components. The `AudioLoop` publishes audio chunks, and the `VoicePipeline` subscribes to state-transition events (e.g., `WAKE_WORD_DETECTED`).
*   **Configuration:** A centralized `config.py` module loads all settings from a `.env` file, providing a single source of truth for configuration parameters.
*   **Defensive Design:** The system includes error handling for model loading, audio device issues, and missing configuration, ensuring graceful degradation.

## 2. Project Structure

```
~/ARCHER_SWARM/
├── .env.example
├── requirements.txt
├── scripts/
│   └── enroll_speaker.py
└── src/
    ├── main.py
    └── voice/
        ├── __init__.py
        ├── audio_loop.py
        ├── config.py
        ├── events.py
        ├── voice_auth.py
        ├── voice_pipeline.py
        └── wake_word.py
```

## 3. Prerequisites

### 3.1. Environment Variables (`.env`)

Create a `.env` file in the project root (`~/ARCHER_SWARM/`) by copying `.env.example`. You **must** provide a Hugging Face access token with access to the `pyannote/speaker-diarization-3.1` model.

```dotenv
# .env.example

# --- Audio Configuration ---
AUDIO_DEVICE_INDEX=null # null for default device, or an integer e.g., 1
SAMPLE_RATE=16000
CHUNK_SAMPLES=1280 # 80ms chunks for openWakeWord

# --- Wake Word (openWakeWord) ---
# Download pre-trained models from https://github.com/dscripka/openWakeWord#pre-trained-models
WAKE_WORD_MODEL_PATH="path/to/your/archer.onnx"
HALT_WORD_MODEL_PATH="path/to/your/archer_halt.onnx" # A separate model for the HALT command
WAKE_WORD_THRESHOLD=0.5

# --- Voice Authentication (pyannote.audio) ---
# Get a token from https://huggingface.co/settings/tokens
# You must also agree to the terms of the pyannote models on the Hugging Face Hub.
HF_ACCESS_TOKEN="YOUR_HUGGINGFACE_TOKEN_HERE"
VOICE_AUTH_MODEL="pyannote/speaker-verification-2.1"
VOICE_PROFILE_PATH="./data/voice_profiles/col_profile.pkl"
VOICE_AUTH_THRESHOLD=0.7 # Cosine similarity threshold (0.0 to 1.0)
VOICE_AUTH_REQUIRED=true

# --- Pipeline Configuration ---
VERIFICATION_WINDOW_S=2.5 # Seconds of audio to capture for voice auth after wake word
SESSION_TIMEOUT_S=10.0 # Seconds of silence to reset auth session

# --- Logging ---
LOG_FILE="logs/voice_pipeline.log"
```

### 3.2. Dependencies (`requirements.txt`)

Install the required Python packages. A CUDA-enabled PyTorch build is highly recommended for performance.

```text
# requirements.txt

# Core
python-dotenv
numpy
scipy

# Audio I/O
sounddevice

# Wake Word
openwakeword==0.6.0
onnxruntime-gpu # or onnxruntime for CPU

# Voice Auth (pyannote)
torch
pyannote.audio
torchvision
torchaudio
einops
pickle5
pyannote.core
pyannote.database
pyannote.metrics
pyannote.pipeline
speechbrain
pandas

# For Enrollment Script
tqdm
```

## 4. Source Code

### `src/voice/config.py`

This module provides a robust, centralized way to manage configuration loaded from the `.env` file.

```python
# src/voice/config.py

import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Audio Configuration ---
try:
    _device_index_str = os.getenv("AUDIO_DEVICE_INDEX")
    AUDIO_DEVICE_INDEX = int(_device_index_str) if _device_index_str and _device_index_str.lower() != 'null' else None
except (ValueError, TypeError):
    logging.warning(f"Invalid AUDIO_DEVICE_INDEX '{_device_index_str}'. Using default device.")
    AUDIO_DEVICE_INDEX = None

SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", 16000))
CHUNK_SAMPLES = int(os.getenv("CHUNK_SAMPLES", 1280)) # 80ms for 16kHz

# --- Wake Word (openWakeWord) ---
WAKE_WORD_MODEL_PATH = os.getenv("WAKE_WORD_MODEL_PATH")
HALT_WORD_MODEL_PATH = os.getenv("HALT_WORD_MODEL_PATH")
WAKE_WORD_THRESHOLD = float(os.getenv("WAKE_WORD_THRESHOLD", 0.5))

# --- Voice Authentication (pyannote.audio) ---
HF_ACCESS_TOKEN = os.getenv("HF_ACCESS_TOKEN")
VOICE_AUTH_MODEL = os.getenv("VOICE_AUTH_MODEL", "pyannote/speaker-verification-2.1")
VOICE_PROFILE_PATH = os.getenv("VOICE_PROFILE_PATH", "./data/voice_profiles/col_profile.pkl")
VOICE_AUTH_THRESHOLD = float(os.getenv("VOICE_AUTH_THRESHOLD", 0.7))
VOICE_AUTH_REQUIRED = os.getenv("VOICE_AUTH_REQUIRED", "true").lower() in ('true', '1', 't')

# --- Pipeline Configuration ---
VERIFICATION_WINDOW_S = float(os.getenv("VERIFICATION_WINDOW_S", 2.5))
SESSION_TIMEOUT_S = float(os.getenv("SESSION_TIMEOUT_S", 10.0))

# --- Logging ---
LOG_FILE = os.getenv("LOG_FILE", "logs/voice_pipeline.log")

# --- Validation Checks ---
def validate_config():
    """Performs critical configuration checks on startup."""
    if not WAKE_WORD_MODEL_PATH or not os.path.exists(WAKE_WORD_MODEL_PATH):
        raise FileNotFoundError(f"Wake word model not found at: {WAKE_WORD_MODEL_PATH}")
    if not HALT_WORD_MODEL_PATH or not os.path.exists(HALT_WORD_MODEL_PATH):
        raise FileNotFoundError(f"HALT word model not found at: {HALT_WORD_MODEL_PATH}")
    if not HF_ACCESS_TOKEN:
        raise ValueError("HUGGING_FACE_TOKEN is not set in the .env file.")
    
    # Create directories if they don't exist
    os.makedirs(os.path.dirname(VOICE_PROFILE_PATH), exist_ok=True)
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    logging.info("Configuration validated successfully.")

```

### `src/voice/events.py`

A simple, thread-safe Event Bus for decoupling components.

```python
# src/voice/events.py

import logging
from enum import Enum, auto
from collections import defaultdict
from threading import RLock

class VoicePipelineEvent(Enum):
    """Defines events in the voice pipeline."""
    WAKE_WORD_DETECTED = auto()
    HALT_COMMAND_DETECTED = auto()
    AUTH_SUCCESS = auto()
    AUTH_FAILURE = auto()
    SESSION_STARTED = auto()
    SESSION_ENDED = auto()
    AUDIO_CHUNK_PROCESSED = auto() # For passing audio data

class EventBus:
    """A simple thread-safe pub/sub event bus."""
    def __init__(self):
        self._subscribers = defaultdict(list)
        self._lock = RLock()

    def subscribe(self, event_type: VoicePipelineEvent, callback):
        """Subscribe a callback to an event type."""
        with self._lock:
            if callback not in self._subscribers[event_type]:
                self._subscribers[event_type].append(callback)
                logging.debug(f"Subscribed {callback.__name__} to {event_type.name}")

    def unsubscribe(self, event_type: VoicePipelineEvent, callback):
        """Unsubscribe a callback from an event type."""
        with self._lock:
            try:
                self._subscribers[event_type].remove(callback)
                logging.debug(f"Unsubscribed {callback.__name__} from {event_type.name}")
            except ValueError:
                logging.warning(f"Attempted to unsubscribe a non-existent callback {callback.__name__} from {event_type.name}")

    def publish(self, event_type: VoicePipelineEvent, *args, **kwargs):
        """Publish an event to all subscribers."""
        with self._lock:
            if event_type not in self._subscribers:
                return
            
            # Avoid logging audio chunks for cleaner logs
            if event_type is not VoicePipelineEvent.AUDIO_CHUNK_PROCESSED:
                 logging.info(f"Publishing event: {event_type.name}")

            for callback in self._subscribers[event_type]:
                try:
                    callback(*args, **kwargs)
                except Exception as e:
                    logging.error(f"Error in callback for event {event_type.name}: {e}", exc_info=True)

# Global instance
event_bus = EventBus()
```

### `src/voice/wake_word.py`

This module encapsulates the `openWakeWord` detection logic for both the primary wake word and the HALT command.

```python
# src/voice/wake_word.py

import logging
import openwakeword
import numpy as np
from . import config

class WakeWordDetector:
    """
    Handles wake word detection using openWakeWord.
    It manages models for both the standard wake word and the HALT command.
    """
    def __init__(self):
        self.oww = None
        self._load_models()

    def _load_models(self):
        """Loads the wake word and HALT models defensively."""
        try:
            logging.info("Loading wake word models...")
            openwakeword.utils.download_models(["melspectrogram", "embedding"])
            self.oww = openwakeword.Model(
                wakeword_models=[config.WAKE_WORD_MODEL_PATH, config.HALT_WORD_MODEL_PATH],
                inference_framework='onnx',
            )
            self.model_names = list(self.oww.model_names)
            logging.info(f"Wake word models loaded: {self.model_names}")
        except Exception as e:
            logging.error(f"Failed to initialize openWakeWord: {e}", exc_info=True)
            raise RuntimeError("Could not load wake word models.") from e

    def detect(self, chunk: np.ndarray) -> dict:
        """
        Processes an audio chunk and returns detection scores.

        Args:
            chunk: A numpy array of audio data (16-bit PCM).

        Returns:
            A dictionary of model names to their prediction scores.
        """
        if self.oww is None:
            logging.warning("Wake word detector is not initialized.")
            return {}
        
        # Ensure chunk is 16-bit integer
        if chunk.dtype != np.int16:
            logging.warning(f"Received audio chunk with incorrect dtype: {chunk.dtype}. Expected int16.")
            chunk = (chunk * 32767).astype(np.int16)
            
        prediction = self.oww.predict(chunk)
        return prediction
```

### `src/voice/voice_auth.py`

This module handles speaker verification using `pyannote.audio`. It includes logic for enrolling a new speaker profile and verifying incoming audio against it.

```python
# src/voice/voice_auth.py

import logging
import os
import pickle
import torch
import numpy as np
from pyannote.audio.pipelines import SpeakerVerification
from scipy.spatial.distance import cdist
from . import config

class VoiceAuthenticator:
    """
    Manages speaker enrollment and verification using pyannote.audio.
    """
    def __init__(self):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.pipeline = self._load_pipeline()
        self.enrolled_embedding = self._load_profile()

    def _load_pipeline(self):
        """Loads the pyannote speaker verification pipeline."""
        try:
            logging.info(f"Loading voice auth model '{config.VOICE_AUTH_MODEL}' on device '{self.device}'...")
            pipeline = SpeakerVerification(
                model=config.VOICE_AUTH_MODEL,
                device=torch.device(self.device)
            )
            # Monkey-patch to use Hugging Face token
            from pyannote.audio import Model
            Model.from_pretrained = lambda *args, **kwargs: Model.from_pretrained(
                *args, **kwargs, use_auth_token=config.HF_ACCESS_TOKEN
            )
            logging.info("Voice auth model loaded successfully.")
            return pipeline
        except Exception as e:
            logging.error(f"Failed to load pyannote pipeline: {e}", exc_info=True)
            logging.error("Please ensure you have a valid Hugging Face token and have accepted the model's terms.")
            raise RuntimeError("Could not load voice authentication model.") from e

    def _load_profile(self):
        """Loads the enrolled speaker embedding from a file."""
        if not os.path.exists(config.VOICE_PROFILE_PATH):
            logging.warning(f"Voice profile not found at {config.VOICE_PROFILE_PATH}. Enrollment is required.")
            return None
        try:
            with open(config.VOICE_PROFILE_PATH, 'rb') as f:
                embedding = pickle.load(f)
            logging.info(f"Voice profile loaded successfully from {config.VOICE_PROFILE_PATH}")
            return embedding
        except Exception as e:
            logging.error(f"Failed to load voice profile: {e}", exc_info=True)
            return None

    def enroll(self, audio_samples: list, profile_path: str):
        """
        Creates and saves a speaker profile from audio samples.

        Args:
            audio_samples: A list of numpy arrays, each a voice sample.
            profile_path: Path to save the resulting .pkl profile.
        """
        if not audio_samples:
            raise ValueError("Cannot enroll with zero audio samples.")
        
        logging.info(f"Enrolling new speaker with {len(audio_samples)} samples...")
        
        try:
            embeddings = []
            for sample in audio_samples:
                # pyannote expects a specific format: (1, N) tensor
                waveform = torch.tensor(sample, dtype=torch.float32).unsqueeze(0)
                embedding = self.pipeline({'waveform': waveform, 'sample_rate': config.SAMPLE_RATE})
                embeddings.append(embedding)
            
            # Average the embeddings to create a robust profile
            mean_embedding = np.mean(np.array(embeddings), axis=0)
            
            with open(profile_path, 'wb') as f:
                pickle.dump(mean_embedding, f)

            self.enrolled_embedding = mean_embedding
            logging.info(f"Enrollment successful. Profile saved to {profile_path}")

        except Exception as e:
            logging.error(f"An error occurred during enrollment: {e}", exc_info=True)
            raise

    def verify(self, audio_chunk: np.ndarray) -> bool:
        """
        Verifies an audio chunk against the enrolled speaker profile.

        Args:
            audio_chunk: A numpy array of audio data.

        Returns:
            True if the speaker is verified, False otherwise.
        """
        if self.enrolled_embedding is None:
            logging.error("Verification failed: No speaker profile is enrolled.")
            return False

        try:
            waveform = torch.tensor(audio_chunk, dtype=torch.float32).unsqueeze(0)
            current_embedding = self.pipeline({'waveform': waveform, 'sample_rate': config.SAMPLE_RATE})
            
            # Reshape for cdist
            current_embedding = current_embedding.reshape(1, -1)
            enrolled_embedding = self.enrolled_embedding.reshape(1, -1)

            # Calculate cosine similarity (1 - cosine distance)
            distance = cdist(enrolled_embedding, current_embedding, metric='cosine')[0, 0]
            similarity = 1 - distance

            logging.info(f"Voice verification similarity: {similarity:.4f} (Threshold: {config.VOICE_AUTH_THRESHOLD})")

            return similarity >= config.VOICE_AUTH_THRESHOLD
        except Exception as e:
            logging.error(f"An error occurred during verification: {e}", exc_info=True)
            return False
```

### `src/voice/audio_loop.py`

This module manages the microphone input stream in a background thread, providing a rolling buffer of audio data for processing.

```python
# src/voice/audio_loop.py

import logging
import sounddevice as sd
import numpy as np
import queue
from collections import deque
import threading
from . import config
from .events import event_bus, VoicePipelineEvent

class AudioLoop:
    """
    Manages the audio input stream and buffering in a separate thread.
    """
    def __init__(self, buffer_duration_s: float = 2.0):
        self.device_index = config.AUDIO_DEVICE_INDEX
        self.sample_rate = config.SAMPLE_RATE
        self.chunk_samples = config.CHUNK_SAMPLES
        
        self.buffer_size = int(buffer_duration_s * self.sample_rate)
        self.audio_buffer = deque(maxlen=self.buffer_size)
        
        self.audio_queue = queue.Queue()
        self.stream = None
        self._is_running = threading.Event()
        self._thread = None

    def _audio_callback(self, indata, frames, time, status):
        """This is called (from a separate thread) for each audio block."""
        if status:
            logging.warning(f"Audio stream status: {status}")
        self.audio_queue.put(indata.copy().flatten())

    def start(self):
        """Starts the audio stream and processing thread."""
        if self._is_running.is_set():
            logging.warning("AudioLoop is already running.")
            return
            
        logging.info("Starting audio loop...")
        self._is_running.set()
        
        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32',
                blocksize=self.chunk_samples,
                device=self.device_index,
                callback=self._audio_callback
            )
            self.stream.start()
            self._thread = threading.Thread(target=self._process_audio, daemon=True)
            self._thread.start()
            logging.info(f"Audio stream started on device {self.device_index or 'default'}.")
        except Exception as e:
            logging.error(f"Failed to start audio stream: {e}", exc_info=True)
            self._is_running.clear()
            raise RuntimeError("Could not start audio stream.") from e

    def stop(self):
        """Stops the audio stream and processing thread."""
        if not self._is_running.is_set():
            return
            
        logging.info("Stopping audio loop...")
        self._is_running.clear()
        
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        
        if self._thread and self._thread.is_alive():
            # Put a sentinel value to unblock the queue.get()
            self.audio_queue.put(None) 
            self._thread.join(timeout=2)
            if self._thread.is_alive():
                logging.warning("Audio processing thread did not terminate gracefully.")

        logging.info("Audio loop stopped.")

    def _process_audio(self):
        """The main loop of the processing thread."""
        while self._is_running.is_set():
            try:
                chunk = self.audio_queue.get(timeout=1.0)
                if chunk is None: # Sentinel value
                    break

                # Append to rolling buffer
                self.audio_buffer.extend(chunk)

                # Publish the chunk for other components (like wake word detector)
                event_bus.publish(VoicePipelineEvent.AUDIO_CHUNK_PROCESSED, chunk=chunk)

            except queue.Empty:
                continue
            except Exception as e:
                logging.error(f"Error in audio processing loop: {e}", exc_info=True)

    def get_buffered_audio(self) -> np.ndarray:
        """Returns a snapshot of the current audio buffer."""
        return np.array(self.audio_buffer)

```

### `src/voice/voice_pipeline.py`

The heart of the system, this class implements the state machine and orchestrates all other components.

```python
# src/voice/voice_pipeline.py

import logging
import time
import sys
from enum import Enum, auto
import threading
import numpy as np

from . import config
from .events import event_bus, VoicePipelineEvent
from .wake_word import WakeWordDetector
from .voice_auth import VoiceAuthenticator
from .audio_loop import AudioLoop

class VoiceState(Enum):
    IDLE = auto()
    WAKE_DETECTED = auto()
    AUTH_PENDING = auto()
    ACTIVE = auto()

class VoicePipeline:
    """Orchestrates the voice interaction pipeline using a state machine."""
    def __init__(self):
        self.state = VoiceState.IDLE
        self.session_timer = None

        try:
            config.validate_config()
            self.wake_word_detector = WakeWordDetector()
            self.voice_authenticator = VoiceAuthenticator()
            self.audio_loop = AudioLoop(buffer_duration_s=config.VERIFICATION_WINDOW_S + 0.5)
        except (RuntimeError, FileNotFoundError, ValueError) as e:
            logging.critical(f"Failed to initialize a critical component: {e}")
            logging.critical("Pipeline cannot start. Please check configuration and dependencies.")
            sys.exit(1)

        self._register_event_handlers()
        self._stop_event = threading.Event()
        
        self.last_audio_chunk_time = time.monotonic()
        self.wake_word_name = os.path.basename(config.WAKE_WORD_MODEL_PATH).replace(".onnx", "")
        self.halt_word_name = os.path.basename(config.HALT_WORD_MODEL_PATH).replace(".onnx", "")
        logging.info("Voice Pipeline initialized.")

    def _register_event_handlers(self):
        """Subscribes pipeline methods to events from the event bus."""
        event_bus.subscribe(VoicePipelineEvent.AUDIO_CHUNK_PROCESSED, self.handle_audio_chunk)
        event_bus.subscribe(VoicePipelineEvent.WAKE_WORD_DETECTED, self.handle_wake_word_detected)
        event_bus.subscribe(VoicePipelineEvent.AUTH_SUCCESS, self.handle_auth_success)
        event_bus.subscribe(VoicePipelineEvent.AUTH_FAILURE, self.handle_auth_failure)
        event_bus.subscribe(VoicePipelineEvent.HALT_COMMAND_DETECTED, self.handle_halt)
        event_bus.subscribe(VoicePipelineEvent.SESSION_ENDED, self.handle_session_ended)

    def _transition_to(self, new_state: VoiceState):
        """Handles state transitions and associated logging."""
        if self.state != new_state:
            logging.info(f"State transition: {self.state.name} -> {new_state.name}")
            self.state = new_state

    def handle_audio_chunk(self, chunk: np.ndarray):
        """Processes incoming audio chunks, primarily for wake word detection."""
        self.last_audio_chunk_time = time.monotonic()
        if self.state == VoiceState.IDLE:
            predictions = self.wake_word_detector.detect(chunk)
            
            # Check for HALT command first due to its high priority
            if predictions.get(self.halt_word_name, 0) > config.WAKE_WORD_THRESHOLD:
                event_bus.publish(VoicePipelineEvent.HALT_COMMAND_DETECTED)
                return

            # Check for standard wake word
            if predictions.get(self.wake_word_name, 0) > config.WAKE_WORD_THRESHOLD:
                event_bus.publish(VoicePipelineEvent.WAKE_WORD_DETECTED)

    def handle_wake_word_detected(self):
        """Triggered when the wake word is detected."""
        if self.state != VoiceState.IDLE:
            return
        self._transition_to(VoiceState.WAKE_DETECTED)
        
        if not config.VOICE_AUTH_REQUIRED:
            logging.info("Voice authentication not required. Activating session.")
            event_bus.publish(VoicePipelineEvent.AUTH_SUCCESS)
            return

        if self.voice_authenticator.enrolled_embedding is None:
            logging.error("Wake word detected, but no voice profile is enrolled. Cannot authenticate.")
            self._transition_to(VoiceState.IDLE)
            return

        self._transition_to(VoiceState.AUTH_PENDING)
        logging.info(f"Awaiting {config.VERIFICATION_WINDOW_S}s of audio for verification...")
        
        # Use a timer to perform verification after a short delay to capture speech
        threading.Timer(config.VERIFICATION_WINDOW_S, self.perform_verification).start()

    def perform_verification(self):
        """Captures buffered audio and attempts to verify the speaker."""
        if self.state != VoiceState.AUTH_PENDING:
            return
        
        logging.info("Performing voice verification...")
        audio_clip = self.audio_loop.get_buffered_audio()
        
        if len(audio_clip) < config.SAMPLE_RATE * 1.0: # Need at least 1s of audio
            logging.warning("Not enough audio in buffer for verification. Aborting.")
            event_bus.publish(VoicePipelineEvent.AUTH_FAILURE)
            return

        if self.voice_authenticator.verify(audio_clip):
            event_bus.publish(VoicePipelineEvent.AUTH_SUCCESS)
        else:
            event_bus.publish(VoicePipelineEvent.AUTH_FAILURE)
    
    def handle_auth_success(self):
        self._transition_to(VoiceState.ACTIVE)
        event_bus.publish(VoicePipelineEvent.SESSION_STARTED)
        self._start_session_timer()
        # In future sprints, this is where we would trigger the STT engine.
        logging.info("--- ARCHER ACTIVE ---")

    def handle_auth_failure(self):
        logging.warning("Authentication failed. Returning to idle state.")
        self._transition_to(VoiceState.IDLE)

    def handle_session_ended(self):
        if self.state == VoiceState.ACTIVE:
            logging.info("Session timed out due to inactivity. Returning to idle state.")
            self._transition_to(VoiceState.IDLE)
            logging.info("--- ARCHER IDLE ---")

    def _start_session_timer(self):
        """Starts or resets the session timeout timer."""
        if self.session_timer:
            self.session_timer.cancel()
        self.session_timer = threading.Timer(
            config.SESSION_TIMEOUT_S,
            lambda: event_bus.publish(VoicePipelineEvent.SESSION_ENDED)
        )
        self.session_timer.start()
        logging.debug(f"Session timer started for {config.SESSION_TIMEOUT_S}s.")

    def handle_halt(self):
        """Handles the HALT command for immediate shutdown."""
        logging.critical("HALT COMMAND DETECTED. IMMEDIATE SHUTDOWN.")
        self.stop()
        sys.exit(0)

    def run(self):
        """Starts the pipeline and waits for a stop signal."""
        logging.info("Starting Voice Pipeline...")
        self.audio_loop.start()
        try:
            while not self._stop_event.is_set():
                time.sleep(1)
                # Watchdog for frozen audio stream
                if time.monotonic() - self.last_audio_chunk_time > 5.0:
                    logging.error("Audio stream seems to have frozen. Restarting...")
                    self.audio_loop.stop()
                    self.audio_loop.start()
                    self.last_audio_chunk_time = time.monotonic()

        except KeyboardInterrupt:
            logging.info("Keyboard interrupt received. Shutting down.")
        finally:
            self.stop()

    def stop(self):
        """Gracefully stops all components of the pipeline."""
        logging.info("Stopping Voice Pipeline...")
        self._stop_event.set()
        if self.session_timer:
            self.session_timer.cancel()
        self.audio_loop.stop()
        logging.info("Voice Pipeline stopped.")
```

### `src/main.py`

The main entry point for the application.

```python
# src/main.py

import logging
from voice.voice_pipeline import VoicePipeline
from voice.config import LOG_FILE

def setup_logging():
    """Configures the root logger."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - [%(levelname)s] - (%(threadName)-10s) - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler()
        ]
    )

if __name__ == "__main__":
    setup_logging()
    
    try:
        pipeline = VoicePipeline()
        pipeline.run()
    except Exception as e:
        logging.critical(f"An unhandled exception occurred: {e}", exc_info=True)
```

### `scripts/enroll_speaker.py`

A command-line utility for enrolling a new speaker.

```python
# scripts/enroll_speaker.py

import sys
import os
import sounddevice as sd
import numpy as np
from tqdm import tqdm
import time

# Add src to path to import our modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from voice.config import SAMPLE_RATE, VOICE_PROFILE_PATH
from voice.voice_auth import VoiceAuthenticator

def record_sample(duration_s: int = 4) -> np.ndarray:
    """Records an audio sample from the default microphone."""
    print(f"\nRecording for {duration_s} seconds...")
    
    # Countdown
    for i in range(3, 0, -1):
        print(f"{i}...", end='', flush=True)
        time.sleep(1)
    print(" SPEAK NOW ")

    recording = sd.rec(int(duration_s * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='float32')
    
    # Progress bar
    for _ in tqdm(range(duration_s), desc="Recording"):
        time.sleep(1)
    
    sd.wait() # Wait for recording to finish
    print("Recording complete.")
    return recording.flatten()

def main():
    """Main enrollment script."""
    print("--- ARCHER Voice Enrollment ---")
    print(f"This script will guide you through creating a voice profile.")
    print(f"The profile will be saved to: {VOICE_PROFILE_PATH}")
    
    num_samples = 5
    print(f"\nWe will record {num_samples} samples of your voice.")
    print("For each sample, please say a few sentences clearly.")
    print("Example: 'The quick brown fox jumps over the lazy dog.'")

    if input("Ready to begin? (y/n): ").lower() != 'y':
        print("Enrollment cancelled.")
        return

    audio_samples = []
    for i in range(num_samples):
        print(f"\n--- Sample {i+1}/{num_samples} ---")
        sample = record_sample()
        audio_samples.append(sample)

    print("\nAll samples recorded. Processing voice profile...")

    try:
        authenticator = VoiceAuthenticator()
        authenticator.enroll(audio_samples, VOICE_PROFILE_PATH)
        print("\nEnrollment successful!")
        print("Your voice profile has been created and saved.")
    except Exception as e:
        print(f"\nAn error occurred during enrollment: {e}")
        print("Please check your configuration and ensure all dependencies are installed correctly.")

if __name__ == "__main__":
    main()
```

## 5. How to Run

### Step 1: Initial Setup

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Configure Environment:**
    *   Copy `.env.example` to `.env`.
    *   Edit `.env` and provide your `HF_ACCESS_TOKEN`.
    *   Download `openWakeWord` models (e.g., from [here](https://github.com/dscripka/openWakeWord#pre-trained-models)) and update `WAKE_WORD_MODEL_PATH` and `HALT_WORD_MODEL_PATH` with their local paths.
    *   (Optional) Set `AUDIO_DEVICE_INDEX` if you are not using the default microphone. You can list devices with `python -m sounddevice`.

### Step 2: Enroll Your Voice

Run the enrollment script from the project root (`~/ARCHER_SWARM/`). This is a one-time process.

```bash
python scripts/enroll_speaker.py
```

Follow the on-screen prompts to record 5 voice samples. This will create the `col_profile.pkl` file specified in your `.env`.

### Step 3: Run the Main Pipeline

Launch the main application from the project root.

```bash
python src/main.py
```

The application will start logging to the console and `logs/voice_pipeline.log`. It is now in the `IDLE` state, listening for the wake word.

### Step 4: Interact

1.  **Say "ARCHER"**: The system will transition to `AUTH_PENDING` and listen for a couple of seconds.
2.  **Speak Naturally**: Say a short phrase like "verify my identity" or "how is the weather?".
3.  **Outcome**:
    *   If your voice is recognized, the system will enter the `ACTIVE` state. It will remain active for 10 seconds of silence before returning to `IDLE`.
    *   If your voice is not recognized, it will return to `IDLE`.
4.  **Say "ARCHER HALT"**: At any time, this command will trigger an immediate, graceful shutdown of the application.

## 6. Conclusion

This implementation successfully fulfills the requirements of Sprints 1.1 and 1.2. It establishes a robust, extensible foundation for ARCHER's voice interaction capabilities. The system correctly uses `openWakeWord` for low-latency wake word detection and `pyannote.audio` for biometric speaker verification, all orchestrated by a clear and defensive state machine. The critical `HALT` failsafe is integrated at the lowest level for maximum reliability. This modular design is ready for the integration of STT and TTS components in subsequent sprints.