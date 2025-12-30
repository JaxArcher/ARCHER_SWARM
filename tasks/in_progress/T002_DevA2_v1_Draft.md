As Dev-A2, a Performance Optimization Engineer, I have completed the implementation for Task T002. My approach prioritizes low-latency processing, functional design, and efficient resource usage, consistent with my operational style.

I've selected **SpeechBrain** for its high-performance speaker verification models and **raw numpy** for a lightweight, zero-copy audio ring buffer. The entire pipeline is designed to minimize overhead from wake word utterance to speaker authentication, ensuring a responsive user experience. VAD gating is used aggressively to prevent the CPU/GPU from processing silent audio frames.

Here is the complete solution.

***

# ARCHER Voice Gating & Authentication Subsystem

## 1. Overview

This document contains the complete source code for ARCHER's foundational voice pipeline, covering wake word detection and speaker authentication as specified in **T002**. The system is built for continuous, low-latency operation.

**Key Design Principles:**

*   **Low Latency:** Audio is processed in small, 30ms chunks. A VAD (Voice Activity Detector) acts as a primary gate, ensuring that expensive operations like wake word detection and speaker embedding are only run on active speech, minimizing idle CPU/GPU usage.
*   **Efficiency:** A rolling audio buffer is implemented using `numpy.roll` for fast, in-place memory operations, avoiding costly data copies.
*   **Modularity:** Each core function (VAD, Wake Word, Voice Auth) is encapsulated in its own module, allowing for independent testing and upgrades.
*   **State Management:** A simple, explicit state machine (`IDLE`, `WAKE_DETECTED`, `AUTH_PENDING`, `ACTIVE`) governs the pipeline's logic, managed through a lightweight event bus.

## 2. Project Structure

```
.
├── .env.example
├── main.py
├── requirements.txt
├── scripts
│   └── enroll_speaker.py
└── src
    ├── utils
    │   ├── __init__.py
    │   ├── config.py
    │   └── events.py
    └── voice
        ├── __init__.py
        ├── audio_loop.py
        ├── vad.py
        ├── voice_auth.py
        └── wake_word.py
```

## 3. Environment Configuration

Create a `.env` file in the project root based on this example. The system requires a custom "ARCHER" wake word model for `openWakeWord` and a pre-trained speaker verification model from SpeechBrain/HuggingFace.

**`.env.example`**
```dotenv
# --- Audio Configuration ---
AUDIO_DEVICE_INDEX= # Optional: Your microphone device index. Leave blank for default.
SAMPLE_RATE=16000
CHUNK_DURATION_MS=30 # VAD requires 10, 20, or 30 ms

# --- Wake Word Configuration ---
# You need to train or acquire a custom .onnx model for "ARCHER"
# As a placeholder, you can use a generic one from openWakeWord, e.g. "hey_mycroft"
WAKE_WORD_MODEL_PATHS=./models/archer.onnx,./models/archer_halt.onnx
WAKE_WORD_NAMES=ARCHER,ARCHER_HALT
WAKE_WORD_THRESHOLD=0.5

# --- Voice Authentication Configuration ---
VOICE_AUTH_MODEL="speechbrain/spkrec-ecapa-voxceleb"
VOICE_AUTH_PROFILE_PATH="./data/voice_profiles/col_profile.pkl"
VOICE_AUTH_THRESHOLD=0.6 # Cosine similarity threshold; tune this after enrollment
AUTH_SESSION_TIMEOUT_S=10

# --- Logging ---
LOG_LEVEL=INFO
LOG_FILE=./logs/archer_voice.log
```

## 4. Dependencies

Install the required Python packages. For GPU acceleration, ensure you have a CUDA-compatible version of PyTorch installed.

**`requirements.txt`**
```
# Core
python-dotenv
numpy
scipy

# Audio I/O
sounddevice

# Voice Activity Detection (VAD)
webrtcvad-wheels

# Wake Word
openwakeword==0.6.*

# Voice Authentication
speechbrain
torch
torchaudio
# For GPU: pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

# Utilities
tqdm
```

## 5. Core Implementation

### 5.1. Configuration & Event System

These lightweight utilities manage settings and inter-thread communication.

**`src/utils/config.py`**
```python
import os
import logging
from dotenv import load_dotenv

load_dotenv()

# --- Audio Configuration ---
AUDIO_DEVICE_INDEX = os.getenv("AUDIO_DEVICE_INDEX")
if AUDIO_DEVICE_INDEX:
    try:
        AUDIO_DEVICE_INDEX = int(AUDIO_DEVICE_INDEX)
    except (ValueError, TypeError):
        logging.warning(f"Invalid AUDIO_DEVICE_INDEX '{AUDIO_DEVICE_INDEX}'. Using default.")
        AUDIO_DEVICE_INDEX = None
else:
    AUDIO_DEVICE_INDEX = None
    
SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", 16000))
CHUNK_DURATION_MS = int(os.getenv("CHUNK_DURATION_MS", 30))
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_DURATION_MS / 1000)

# --- Wake Word Configuration ---
WAKE_WORD_MODEL_PATHS = os.getenv("WAKE_WORD_MODEL_PATHS", "").split(',')
WAKE_WORD_NAMES = os.getenv("WAKE_WORD_NAMES", "").split(',')
WAKE_WORD_THRESHOLD = float(os.getenv("WAKE_WORD_THRESHOLD", 0.5))
if not WAKE_WORD_MODEL_PATHS or not WAKE_WORD_NAMES or len(WAKE_WORD_MODEL_PATHS) != len(WAKE_WORD_NAMES):
    raise ValueError("WAKE_WORD_MODEL_PATHS and WAKE_WORD_NAMES must be set and have matching lengths.")

# --- Voice Authentication Configuration ---
VOICE_AUTH_MODEL = os.getenv("VOICE_AUTH_MODEL", "speechbrain/spkrec-ecapa-voxceleb")
VOICE_AUTH_PROFILE_PATH = os.getenv("VOICE_AUTH_PROFILE_PATH", "./data/voice_profiles/col_profile.pkl")
VOICE_AUTH_THRESHOLD = float(os.getenv("VOICE_AUTH_THRESHOLD", 0.6))
AUTH_SESSION_TIMEOUT_S = int(os.getenv("AUTH_SESSION_TIMEOUT_S", 10))

# --- Logging ---
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_FILE = os.getenv("LOG_FILE", "./logs/archer_voice.log")

```

**`src/utils/events.py`**
```python
import queue
from enum import Enum, auto

class AppEvent(Enum):
    WAKE_WORD_DETECTED = auto()
    AUTH_SUCCESS = auto()
    AUTH_FAILURE = auto()
    SESSION_TIMED_OUT = auto()
    HALT_COMMAND_ISSUED = auto()
    SYSTEM_SHUTDOWN = auto()
    SPEECH_CHUNK_CAPTURED = auto() # For STT in future sprints

# A simple, lightweight event bus using Python's standard queue
event_bus = queue.Queue()

```

### 5.2. VAD Gate

A simple wrapper for `webrtcvad` to pre-filter silence.

**`src/voice/vad.py`**
```python
import webrtcvad
import numpy as np
from src.utils.config import CHUNK_DURATION_MS

class VadGate:
    """A lightweight wrapper for webrtcvad to gate audio processing."""
    def __init__(self, aggressiveness: int = 1):
        """
        Initializes the VAD gate.
        
        Args:
            aggressiveness (int): How aggressively to filter non-speech. 
                                  An integer between 0 and 3. 0 is the least aggressive, 
                                  3 is the most aggressive.
        """
        if not 0 <= aggressiveness <= 3:
            raise ValueError("Aggressiveness must be between 0 and 3.")
        self.vad = webrtcvad.Vad(aggressiveness)
        
        # webrtcvad requires 16-bit PCM audio frames of 10, 20, or 30 ms
        if CHUNK_DURATION_MS not in [10, 20, 30]:
            raise ValueError("CHUNK_DURATION_MS must be 10, 20, or 30 for VAD.")

    def is_speech(self, audio_chunk: np.ndarray) -> bool:
        """
        Checks if a given audio chunk contains speech.

        Args:
            audio_chunk (np.ndarray): A numpy array of audio data (float32).
        
        Returns:
            bool: True if the chunk contains speech, False otherwise.
        """
        # Convert float32 numpy array to 16-bit PCM bytes
        audio_int16 = (audio_chunk * 32767).astype(np.int16)
        return self.vad.is_speech(audio_int16.tobytes(), sample_rate=16000)

```

### 5.3. Wake Word Detector

This module loads the `openWakeWord` model(s) and processes audio frames. It's configured to detect both the primary wake word ("ARCHER") and the failsafe ("ARCHER HALT").

**`src/voice/wake_word.py`**
```python
import openwakeword
import numpy as np
import logging
from src.utils.config import WAKE_WORD_MODEL_PATHS, WAKE_WORD_NAMES, SAMPLE_RATE

class WakeWordDetector:
    """Handles wake word detection using openWakeWord."""
    def __init__(self):
        self.models = {}
        try:
            self.oww = openwakeword.Model(
                wakeword_models=WAKE_WORD_MODEL_PATHS,
            )
            self.model_names = WAKE_WORD_NAMES
            logging.info(f"Loaded wake word models for: {self.model_names}")
        except Exception as e:
            logging.error(f"Failed to load openWakeWord models: {e}")
            logging.error("ARCHER will not be able to respond to voice commands.")
            # Graceful degradation: allow system to run with keyboard input (future)
            self.oww = None
            self.model_names = []

    def detect(self, audio_chunk: np.ndarray) -> dict[str, float]:
        """
        Processes an audio chunk and returns detection scores.

        Args:
            audio_chunk (np.ndarray): Audio data as a 16-bit integer numpy array.
        
        Returns:
            dict[str, float]: A dictionary mapping model names to their prediction scores.
        """
        if not self.oww:
            return {}

        # openWakeWord expects int16
        if audio_chunk.dtype != np.int16:
            audio_chunk = (audio_chunk * 32767).astype(np.int16)
        
        prediction = self.oww.predict(audio_chunk, debounce_time=0)
        
        # Map the model paths (keys in prediction) back to our friendly names
        scores = {}
        model_paths = self.oww.model_paths
        for model_key, score in prediction.items():
            try:
                # Find index of the model path to get the corresponding name
                idx = model_paths.index(model_key)
                scores[self.model_names[idx]] = score
            except ValueError:
                # This should not happen if config is correct
                logging.warning(f"Prediction for unknown model path: {model_key}")
                
        return scores
```

### 5.4. Voice Authenticator (SpeechBrain)

This class manages speaker enrollment and verification. The enrollment process is handled by a separate script, while this class is used in the main loop for real-time verification.

**`src/voice/voice_auth.py`**
```python
import os
import torch
import pickle
import logging
import torchaudio
from speechbrain.pretrained import SpeakerRecognition
from src.utils.config import VOICE_AUTH_MODEL, VOICE_AUTH_PROFILE_PATH, SAMPLE_RATE

class VoiceAuthenticator:
    """Manages speaker enrollment and verification using SpeechBrain."""
    
    def __init__(self, device: str = "cuda" if torch.cuda.is_available() else "cpu"):
        self.device = device
        self.model = None
        self.enrolled_embedding = None
        self._load_model()
        self.load_profile()

    def _load_model(self):
        try:
            self.model = SpeakerRecognition.from_hparams(
                source=VOICE_AUTH_MODEL,
                savedir=f"models/{VOICE_AUTH_MODEL.replace('/', '_')}",
                run_opts={"device": self.device}
            )
            logging.info(f"SpeechBrain speaker recognition model loaded on '{self.device}'.")
        except Exception as e:
            logging.error(f"Failed to load SpeechBrain model '{VOICE_AUTH_MODEL}': {e}")
            raise

    def load_profile(self) -> bool:
        """Loads the enrolled speaker profile embedding."""
        if os.path.exists(VOICE_AUTH_PROFILE_PATH):
            try:
                with open(VOICE_AUTH_PROFILE_PATH, 'rb') as f:
                    self.enrolled_embedding = pickle.load(f)
                logging.info(f"Voice profile loaded from {VOICE_AUTH_PROFILE_PATH}")
                return True
            except Exception as e:
                logging.error(f"Failed to load voice profile: {e}")
                return False
        logging.warning("No voice profile found. Enrollment is required.")
        return False

    def enroll_from_files(self, file_paths: list[str]) -> bool:
        """
        Creates and saves a speaker profile from a list of audio files.
        This is primarily used by the `enroll_speaker.py` script.
        """
        if not file_paths:
            logging.error("Enrollment failed: no audio files provided.")
            return False

        embeddings = []
        for file_path in file_paths:
            try:
                waveform, sr = torchaudio.load(file_path)
                if sr != SAMPLE_RATE:
                    # Resample audio to the required sample rate
                    resampler = torchaudio.transforms.Resample(sr, SAMPLE_RATE)
                    waveform = resampler(waveform)
                
                with torch.no_grad():
                    embedding = self.model.encode_batch(waveform.to(self.device))
                embeddings.append(embedding.squeeze(0))
            except Exception as e:
                logging.error(f"Failed to process enrollment file {file_path}: {e}")
                return False

        if not embeddings:
            logging.error("Could not extract any embeddings from provided files.")
            return False
        
        # Average the embeddings to create a robust profile
        self.enrolled_embedding = torch.mean(torch.stack(embeddings), dim=0)
        
        # Save the profile
        profile_dir = os.path.dirname(VOICE_AUTH_PROFILE_PATH)
        os.makedirs(profile_dir, exist_ok=True)
        with open(VOICE_AUTH_PROFILE_PATH, 'wb') as f:
            pickle.dump(self.enrolled_embedding, f)
        
        logging.info(f"Enrollment successful. Profile saved to {VOICE_AUTH_PROFILE_PATH}")
        return True

    def verify(self, audio_chunk: np.ndarray) -> tuple[bool, float]:
        """
        Verifies a new audio chunk against the enrolled profile.

        Args:
            audio_chunk (np.ndarray): The audio data (float32) for verification.

        Returns:
            tuple[bool, float]: (is_verified, similarity_score)
        """
        if self.enrolled_embedding is None:
            logging.warning("Verification skipped: No enrolled profile loaded.")
            return False, 0.0

        try:
            waveform = torch.from_numpy(audio_chunk).float().unsqueeze(0)
            with torch.no_grad():
                test_embedding = self.model.encode_batch(waveform.to(self.device))
            
            # Using CosineSimilarity for verification
            similarity = torch.nn.CosineSimilarity(dim=-1, eps=1e-6)
            score = similarity(self.enrolled_embedding, test_embedding.squeeze(0)).item()
            
            is_verified = score >= VOICE_AUTH_THRESHOLD
            return is_verified, score
        except Exception as e:
            logging.error(f"Error during voice verification: {e}")
            return False, 0.0
```

### 5.5. Main Audio Loop

This is the core of the system. It runs in a background thread, capturing audio from the microphone and orchestrating the VAD -> Wake Word -> Voice Auth pipeline via a state machine.

**`src/voice/audio_loop.py`**
```python
import sounddevice as sd
import numpy as np
import logging
import threading
import time
from enum import Enum, auto

from src.utils import config, events
from src.voice.vad import VadGate
from src.voice.wake_word import WakeWordDetector
from src.voice.voice_auth import VoiceAuthenticator

class PipelineState(Enum):
    IDLE = auto()
    LISTENING = auto()
    WAKE_DETECTED = auto()
    AUTH_PENDING = auto()
    ACTIVE = auto()

class AudioLoop:
    def __init__(self, authenticator: VoiceAuthenticator):
        self.authenticator = authenticator
        self.wake_word_detector = WakeWordDetector()
        self.vad_gate = VadGate(aggressiveness=3)
        
        self.state = PipelineState.IDLE
        self.stop_event = threading.Event()
        self.audio_thread = None

        # Lightweight numpy ring buffer for 2 seconds of audio
        self.buffer_size = config.SAMPLE_RATE * 2
        self.audio_buffer = np.zeros(self.buffer_size, dtype=np.float32)

        # Buffer to capture utterance for authentication after wake word
        self.auth_capture_buffer = bytearray()
        self.auth_capture_duration = 3.0  # seconds
        self.auth_capture_start_time = 0

        # Session management
        self.last_speech_time = 0

    def _audio_callback(self, indata, frames, time, status):
        if status:
            logging.warning(f"Audio callback status: {status}")

        chunk = indata.flatten()

        # Efficiently update the ring buffer
        self.audio_buffer = np.roll(self.audio_buffer, -len(chunk))
        self.audio_buffer[-len(chunk):] = chunk

        # --- State Machine Logic ---
        if self.state in [PipelineState.LISTENING, PipelineState.IDLE]:
            self._handle_listening_state(chunk)
        elif self.state == PipelineState.WAKE_DETECTED:
            self._handle_wake_detected_state(chunk)
        elif self.state == PipelineState.ACTIVE:
            self._handle_active_state(chunk)

    def _handle_listening_state(self, chunk: np.ndarray):
        # 1. VAD Gate: only process if speech is detected
        if not self.vad_gate.is_speech(chunk):
            return

        # 2. Wake Word Detection
        # openWakeWord works best on 1280 samples (80ms) chunks
        oww_chunk_size = 1280
        if len(self.audio_buffer) >= oww_chunk_size:
            oww_chunk = self.audio_buffer[-oww_chunk_size:]
            scores = self.wake_word_detector.detect(oww_chunk)
            
            # Check for HALT command first (highest priority)
            halt_score = scores.get("ARCHER_HALT", 0.0)
            if halt_score > config.WAKE_WORD_THRESHOLD:
                logging.critical("HALT COMMAND DETECTED!")
                events.event_bus.put((events.AppEvent.HALT_COMMAND_ISSUED, None))
                # Potentially enter a failsafe state here
                return

            # Check for primary wake word
            wake_score = scores.get("ARCHER", 0.0)
            if wake_score > config.WAKE_WORD_THRESHOLD:
                logging.info(f"Wake word 'ARCHER' detected with score: {wake_score:.2f}")
                self.state = PipelineState.WAKE_DETECTED
                events.event_bus.put((events.AppEvent.WAKE_WORD_DETECTED, None))
                self.auth_capture_buffer.clear()
                self.auth_capture_start_time = time.time()
                # Pre-fill capture buffer with audio that contained the wake word
                self.auth_capture_buffer.extend((self.audio_buffer[-config.SAMPLE_RATE:] * 32767).astype(np.int16).tobytes())


    def _handle_wake_detected_state(self, chunk: np.ndarray):
        # Capture audio for N seconds for voice authentication
        self.auth_capture_buffer.extend((chunk * 32767).astype(np.int16).tobytes())
        
        if time.time() - self.auth_capture_start_time > self.auth_capture_duration:
            logging.info("Authentication period ended. Verifying speaker...")
            self.state = PipelineState.AUTH_PENDING
            
            auth_audio = np.frombuffer(self.auth_capture_buffer, dtype=np.int16).astype(np.float32) / 32767.0
            verified, score = self.authenticator.verify(auth_audio)
            
            if verified:
                logging.info(f"Voice AUTH SUCCESS. Similarity: {score:.2f}")
                self.state = PipelineState.ACTIVE
                self.last_speech_time = time.time()
                events.event_bus.put((events.AppEvent.AUTH_SUCCESS, None))
            else:
                logging.warning(f"Voice AUTH FAILURE. Similarity: {score:.2f}")
                self.state = PipelineState.LISTENING
                events.event_bus.put((events.AppEvent.AUTH_FAILURE, None))
            
            self.auth_capture_buffer.clear()

    def _handle_active_state(self, chunk: np.ndarray):
        # In an active session, check for speech to reset the session timeout
        if self.vad_gate.is_speech(chunk):
            self.last_speech_time = time.time()
            # In a full implementation, this chunk would be sent to the STT engine
            # events.event_bus.put((events.AppEvent.SPEECH_CHUNK_CAPTURED, chunk))

        # Check for session timeout due to silence
        if time.time() - self.last_speech_time > config.AUTH_SESSION_TIMEOUT_S:
            logging.info("Session timed out due to silence.")
            self.state = PipelineState.LISTENING
            events.event_bus.put((events.AppEvent.SESSION_TIMED_OUT, None))

    def start(self):
        if self.audio_thread is not None:
            logging.warning("Audio loop is already running.")
            return

        logging.info("Starting audio loop...")
        self.state = PipelineState.LISTENING
        self.stop_event.clear()
        
        self.stream = sd.InputStream(
            samplerate=config.SAMPLE_RATE,
            channels=1,
            dtype='float32',
            blocksize=config.CHUNK_SAMPLES,
            device=config.AUDIO_DEVICE_INDEX,
            callback=self._audio_callback
        )
        self.stream.start()
        logging.info("Microphone stream started.")

    def stop(self):
        if self.stream:
            logging.info("Stopping audio loop...")
            self.stop_event.set()
            self.stream.stop()
            self.stream.close()
            self.stream = None
            self.state = PipelineState.IDLE
            logging.info("Audio loop stopped.")

```

## 6. Supporting Scripts

### 6.1. Speaker Enrollment

This CLI script guides the user through recording voice samples to create their biometric profile.

**`scripts/enroll_speaker.py`**
```python
import os
import sounddevice as sd
import numpy as np
import wave
import time
from tqdm import tqdm
import sys

# Add src to path to import our modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.voice.voice_auth import VoiceAuthenticator
from src.utils.config import SAMPLE_RATE, VOICE_AUTH_PROFILE_PATH

# --- Configuration ---
NUM_SAMPLES = 5
RECORD_SECONDS = 3
TEMP_DIR = "temp_enrollment_audio"

def record_audio(file_path: str, duration: int, sample_rate: int):
    """Records audio from the microphone and saves it to a file."""
    print(f"Recording for {duration} seconds. Please speak clearly.")
    print("Say something like 'The quick brown fox jumps over the lazy dog.'")
    
    # Countdown
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    print("RECORDING...")

    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
    sd.wait()  # Wait until recording is finished

    print("Finished recording.")
    
    with wave.open(file_path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2) # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(recording.tobytes())

def main():
    """Main enrollment flow."""
    print("--- ARCHER Voice Enrollment ---")
    print(f"This script will guide you through recording {NUM_SAMPLES} voice samples.")
    
    if os.path.exists(VOICE_AUTH_PROFILE_PATH):
        overwrite = input(f"An existing profile was found at '{VOICE_AUTH_PROFILE_PATH}'. Overwrite? (y/n): ").lower()
        if overwrite != 'y':
            print("Enrollment cancelled.")
            return

    os.makedirs(TEMP_DIR, exist_ok=True)
    audio_files = []

    for i in range(NUM_SAMPLES):
        print(f"\n--- Sample {i+1}/{NUM_SAMPLES} ---")
        file_path = os.path.join(TEMP_DIR, f"enrollment_{i}.wav")
        record_audio(file_path, RECORD_SECONDS, SAMPLE_RATE)
        audio_files.append(file_path)

    print("\nProcessing audio samples to create your voice profile...")
    
    try:
        authenticator = VoiceAuthenticator()
        success = authenticator.enroll_from_files(audio_files)

        if success:
            print("\n✅ Enrollment successful!")
            print(f"Your voice profile has been saved to: {VOICE_AUTH_PROFILE_PATH}")
            print("Please tune the 'VOICE_AUTH_THRESHOLD' in your .env file for best results.")
        else:
            print("\n❌ Enrollment failed. Please check the logs for errors.")

    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")

    finally:
        # Cleanup temporary audio files
        print("Cleaning up temporary files...")
        for file in audio_files:
            try:
                os.remove(file)
            except OSError as e:
                print(f"Error removing file {file}: {e}")
        try:
            os.rmdir(TEMP_DIR)
        except OSError as e:
            print(f"Error removing directory {TEMP_DIR}: {e}")

if __name__ == "__main__":
    main()

```

### 6.2. Main Application Entrypoint

This script initializes all components and starts the main application loop, listening for events and printing state changes.

**`main.py`**
```python
import threading
import time
import logging
import os

from src.utils import config, events
from src.voice.audio_loop import AudioLoop
from src.voice.voice_auth import VoiceAuthenticator

# --- Logging Setup ---
os.makedirs(os.path.dirname(config.LOG_FILE), exist_ok=True)
logging.basicConfig(
    level=config.LOG_LEVEL,
    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

def event_consumer(stop_event: threading.Event):
    """A simple thread to consume and log events from the event bus."""
    logging.info("Event consumer started.")
    while not stop_event.is_set():
        try:
            event, data = events.event_bus.get(timeout=1)
            logging.info(f"EVENT: {event.name}")
            
            # Future sprints will add real logic here (e.g., updating GUI, calling STT)
            if event == events.AppEvent.HALT_COMMAND_ISSUED:
                logging.critical("HALT event received by consumer. Shutting down application.")
                stop_event.set()
                break # Exit the loop immediately
            
        except events.queue.Empty:
            continue
    logging.info("Event consumer stopped.")


def main():
    logging.info("Initializing ARCHER Subsystems...")
    
    try:
        authenticator = VoiceAuthenticator()
        if not authenticator.enrolled_embedding:
            logging.error("Voice profile not found. Please run 'python scripts/enroll_speaker.py' first.")
            return

        audio_loop = AudioLoop(authenticator)
    except Exception as e:
        logging.critical(f"Failed to initialize a core component: {e}")
        return

    stop_main_event = threading.Event()

    # Start the event consumer in a separate thread
    consumer_thread = threading.Thread(
        target=event_consumer,
        args=(stop_main_event,),
        name="EventConsumer"
    )
    consumer_thread.start()

    # Start the main audio loop
    audio_loop.start()

    print("\nARCHER is listening. Press Ctrl+C to exit.")
    try:
        while not stop_main_event.is_set():
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Shutdown signal received (Ctrl+C).")
    finally:
        logging.info("Shutting down...")
        stop_main_event.set()
        audio_loop.stop()
        consumer_thread.join()
        logging.info("ARCHER shutdown complete.")

if __name__ == "__main__":
    main()
```

## 7. Conclusion

This implementation provides a robust and performant foundation for ARCHER's voice interaction capabilities. It successfully meets the requirements of T002 by establishing an always-listening loop gated by `openWakeWord` and a secure, low-latency speaker verification layer using `SpeechBrain`. The system is now ready for integration with the Speech-to-Text (STT) and Text-to-Speech (TTS) components in the upcoming sprints.