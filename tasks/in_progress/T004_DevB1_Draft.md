Of course. As Dev-B1, I will now implement the Passive Observation Pipeline. My focus is on creating a robust, library-heavy, and privacy-conscious solution that fits within the ARCHER architecture.

Here are the deliverables for Task `T004`.

***

### 1. Event Bus (`src/events/bus.py`)

First, a simple, application-wide singleton event bus is required for different components to communicate without direct dependencies.

```python
# src/events/bus.py

"""
A simple singleton publisher-subscriber event bus for the ARCHER system.
Allows decoupled communication between components (e.g., Vision -> Therapist).
"""

from collections import defaultdict
from typing import Callable, Any, DefaultDict, List
import logging

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EventBus:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EventBus, cls).__new__(cls)
            # Use a defaultdict to avoid checking if a key exists before appending
            cls._instance.subscribers: DefaultDict[str, List[Callable]] = defaultdict(list)
            logger.info("EventBus singleton instance created.")
        return cls._instance

    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe a callback function to a specific event type."""
        self.subscribers[event_type].append(callback)
        logger.info(f"Callback {callback.__name__} subscribed to event '{event_type}'")

    def publish(self, event_type: str, *args, **kwargs: Any):
        """Publish an event, calling all subscribed callbacks."""
        if event_type in self.subscribers:
            logger.info(f"Publishing event '{event_type}' with args: {args}, kwargs: {kwargs}")
            for callback in self.subscribers[event_type]:
                try:
                    callback(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Error executing callback for event '{event_type}': {e}", exc_info=True)

# Global instance for easy import and use across the application
bus = EventBus()
```

### 2. Camera Manager (`src/vision/camera_manager.py`)

This utility class ensures that only one part of the system controls the webcam at any given time, preventing resource conflicts.

```python
# src/vision/camera_manager.py

"""
Manages access to the system's webcam to prevent multiple acquisition conflicts.
Uses a threading lock to ensure safe, singleton-like access to the camera resource.
"""

import cv2
import threading
import logging
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

class CameraManager:
    _instance = None
    _lock = threading.Lock()
    _capture: Optional[cv2.VideoCapture] = None
    _camera_index: int = 0

    def __new__(cls, camera_index: int = 0):
        # Ensure only one instance exists application-wide
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(CameraManager, cls).__new__(cls)
                    cls._camera_index = camera_index
        return cls._instance

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()

    def acquire(self) -> bool:
        """Acquires and initializes the camera resource."""
        with self._lock:
            if self._capture is None:
                self._capture = cv2.VideoCapture(self._camera_index)
                if not self._capture.isOpened():
                    logger.error(f"Failed to open camera at index {self._camera_index}.")
                    self._capture = None
                    return False
                logger.info(f"Camera {self._camera_index} acquired successfully.")
                return True
            logger.warning("Camera already acquired. Ignoring request.")
            return True # Already acquired, so considered successful

    def release(self):
        """Releases the camera resource."""
        with self._lock:
            if self._capture is not None:
                self._capture.release()
                self._capture = None
                logger.info(f"Camera {self._camera_index} released.")

    def get_frame(self) -> Tuple[bool, Optional[cv2.typing.MatLike]]:
        """
        Reads a single frame from the acquired camera.
        Returns a tuple of (success_flag, frame).
        """
        with self._lock:
            if self._capture and self._capture.isOpened():
                return self._capture.read()
            else:
                logger.warning("Attempted to get frame, but camera is not acquired.")
                return False, None
```

### 3. Observer (`src/vision/observer.py`)

This is the core component for Phase 2. It processes video frames in memory, extracts metadata, and publishes events, adhering to the strict privacy policy.

```python
# src/vision/observer.py

"""
The 'Eyes' of ARCHER.

This module performs continuous, passive observation via the webcam.
It adheres to a strict privacy policy:
1. Frames are ephemeral and exist only in RAM within a local function scope.
2. No raw video or image data is ever written to disk.
3. The module's output is derived metadata (presence, posture, emotion).
"""

import cv2
import mediapipe as mp
import numpy as np
from deepface import DeepFace
import time
import logging
from typing import Dict, Any, Optional

from src.vision.camera_manager import CameraManager
from src.events.bus import bus

logger = logging.getLogger(__name__)

class Observer:
    """
    Analyzes webcam feed for user presence, posture, and emotion.
    """
    def __init__(self, fps_limit: int = 1):
        self.fps_limit = fps_limit
        self.frame_interval = 1.0 / fps_limit

        # Initialize MediaPipe Solutions
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # State tracking to only fire events on change
        self.last_presence = False
        self.last_posture = "Unknown"
        self.last_emotion = "Unknown"

        # Initialize DeepFace by analyzing a dummy frame.
        # This pre-loads the model to prevent a long delay on the first real frame.
        logger.info("Warming up DeepFace model...")
        try:
            dummy_frame = np.zeros((100, 100, 3), dtype=np.uint8)
            DeepFace.analyze(dummy_frame, actions=['emotion'], enforce_detection=False, silent=True)
            logger.info("DeepFace model ready.")
        except Exception as e:
            logger.error(f"Failed to initialize DeepFace: {e}")

    def _determine_posture(self, landmarks) -> str:
        """Heuristically determines posture from MediaPipe pose landmarks."""
        try:
            # Get landmarks for shoulders and hips
            shoulder_l = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            shoulder_r = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            hip_l = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            hip_r = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]

            # Basic visibility check
            if shoulder_l.visibility < 0.6 or shoulder_r.visibility < 0.6:
                return "Unknown"

            shoulder_y_avg = (shoulder_l.y + shoulder_r.y) / 2
            hip_y_avg = (hip_l.y + hip_r.y) / 2

            # Heuristic for Sitting vs. Standing
            # In a typical webcam view, hips are much lower than shoulders when sitting.
            # When standing, they are closer vertically. This is camera angle dependent.
            is_sitting = (hip_y_avg - shoulder_y_avg) > 0.3 # Threshold may need tuning

            if not is_sitting:
                return "Standing"

            # Heuristic for Slouching (when sitting)
            # If the nose is significantly forward (lower y-value) of the shoulder midpoint
            if nose.y < shoulder_y_avg - 0.08: # Threshold for head drop
                return "Slouching"
            else:
                return "Sitting"

        except (IndexError, AttributeError):
            return "Unknown"

    def _determine_emotion(self, frame: np.ndarray) -> str:
        """Determines the dominant emotion from a frame using DeepFace."""
        try:
            # DeepFace expects BGR, which OpenCV provides.
            analysis = DeepFace.analyze(
                img_path=frame,
                actions=['emotion'],
                enforce_detection=False, # Don't fail if face not found
                silent=True
            )
            # DeepFace returns a list of dictionaries for each face found
            if isinstance(analysis, list) and len(analysis) > 0:
                dominant_emotion = analysis[0]['dominant_emotion']
                # Simplify emotions for state tracking
                if dominant_emotion in ['happy', 'surprise']:
                    return 'Happy'
                if dominant_emotion in ['sad', 'angry', 'fear']:
                    return 'Stressed'
                return 'Neutral'
        except Exception as e:
            # DeepFace can sometimes raise errors if no face is detected
            logger.debug(f"DeepFace analysis failed: {e}")
        return "Unknown"

    def process_frame(self, frame: np.ndarray) -> Optional[Dict[str, Any]]:
        """
        Processes a single frame to extract vision metadata.
        PRIVACY: The `frame` object is discarded after this method returns.
        """
        # --- Presence and Posture Analysis (MediaPipe) ---
        # Convert BGR to RGB for MediaPipe
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image_rgb.flags.writeable = False # Performance optimization
        pose_results = self.pose.process(image_rgb)
        
        presence = pose_results.pose_landmarks is not None
        posture = "Unknown"
        if presence:
            posture = self._determine_posture(pose_results.pose_landmarks.landmark)

        # --- Emotion Analysis (DeepFace) - Run only if user is present ---
        emotion = "Unknown"
        if presence:
            emotion = self._determine_emotion(frame)

        metadata = {
            "presence": presence,
            "posture": posture,
            "emotion": emotion,
            "timestamp": time.time()
        }
        return metadata

    def update_state_and_publish_events(self, metadata: Dict[str, Any]):
        """Compares new metadata with last known state and publishes events on change."""
        # Presence change
        if metadata['presence'] != self.last_presence:
            if metadata['presence']:
                bus.publish("vision.user.arrived")
            else:
                bus.publish("vision.user.left")
            self.last_presence = metadata['presence']
        
        # Posture change
        if metadata['presence'] and metadata['posture'] != self.last_posture:
            if metadata['posture'] == "Slouching":
                bus.publish("vision.posture.bad", new_posture="Slouching")
            elif self.last_posture == "Slouching" and metadata['posture'] == "Sitting":
                bus.publish("vision.posture.good", new_posture="Sitting")
            self.last_posture = metadata['posture']
        
        # Emotion change (optional, can be noisy)
        if metadata['presence'] and metadata['emotion'] != self.last_emotion:
            bus.publish("vision.emotion.changed", new_emotion=metadata['emotion'])
            self.last_emotion = metadata['emotion']

    def run(self):
        """Main loop for continuous observation."""
        logger.info("Observer process starting. Acquiring camera...")
        with CameraManager() as cam:
            if not cam:
                logger.error("Could not start Observer: CameraManager failed to acquire camera.")
                return

            while True:
                start_time = time.time()
                
                success, frame = cam.get_frame()
                if not success:
                    logger.warning("Failed to get frame from camera. Retrying...")
                    time.sleep(self.frame_interval)
                    continue

                # The core analysis logic is here.
                # `frame` is a local variable and will be garbage collected.
                metadata = self.process_frame(frame)
                
                if metadata:
                    logger.debug(f"Observer tick: {metadata}")
                    self.update_state_and_publish_events(metadata)

                # Enforce FPS limit
                elapsed_time = time.time() - start_time
                sleep_time = self.frame_interval - elapsed_time
                if sleep_time > 0:
                    time.sleep(sleep_time)

# Example usage for standalone testing
if __name__ == '__main__':
    def log_event(event_name, **kwargs):
        print(f"EVENT DETECTED: {event_name} | Data: {kwargs}")

    # Subscribe listeners to events from the Observer
    bus.subscribe("vision.user.arrived", lambda: log_event("USER_ARRIVED"))
    bus.subscribe("vision.user.left", lambda: log_event("USER_LEFT"))
    bus.subscribe("vision.posture.bad", lambda new_posture: log_event("POSTURE_BAD", posture=new_posture))
    bus.subscribe("vision.posture.good", lambda new_posture: log_event("POSTURE_GOOD", posture=new_posture))
    bus.subscribe("vision.emotion.changed", lambda new_emotion: log_event("EMOTION_CHANGED", emotion=new_emotion))

    observer = Observer(fps_limit=1)
    observer.run()

```

### 4. Tests (`tests/test_vision.py`)

Unit tests using mock objects and static images to validate the `Observer` logic without needing a live webcam. You would need to add sample images to a `tests/fixtures/` directory for these tests to pass.

```python
# tests/test_vision.py

import unittest
from unittest.mock import MagicMock, patch
import numpy as np
import cv2
import os

# Ensure src is in the path for testing
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vision.observer import Observer
from src.events.bus import bus

# Create dummy fixture images if they don't exist
FIXTURE_DIR = os.path.join(os.path.dirname(__file__), 'fixtures')
if not os.path.exists(FIXTURE_DIR):
    os.makedirs(FIXTURE_DIR)
# Create a blank image for the "no person" case
cv2.imwrite(os.path.join(FIXTURE_DIR, 'no_person.png'), np.zeros((480, 640, 3), dtype=np.uint8))
# You would need to add real images for 'sitting_good.png' and 'slouching.png'
# For this example, we will mock the outputs of the ML models directly.

class TestObserver(unittest.TestCase):

    def setUp(self):
        """Set up a new Observer instance for each test."""
        # We don't want real events firing and printing during tests
        bus.subscribers.clear()
        self.observer = Observer(fps_limit=10) # Use a higher FPS for faster tests
        
    @patch('src.vision.observer.DeepFace.analyze')
    @patch.object(Observer, '_determine_posture', return_value='Sitting')
    @patch.object(Observer, 'pose')
    def test_process_frame_user_present(self, mock_pose, mock_determine_posture, mock_deepface):
        """Test frame processing when a user is present."""
        # Mock MediaPipe to return landmarks (indicating presence)
        mock_pose.process.return_value.pose_landmarks = MagicMock()
        
        # Mock DeepFace to return a neutral emotion
        mock_deepface.return_value = [{'dominant_emotion': 'neutral'}]

        dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        metadata = self.observer.process_frame(dummy_frame)

        self.assertIsNotNone(metadata)
        self.assertTrue(metadata['presence'])
        self.assertEqual(metadata['posture'], 'Sitting')
        self.assertEqual(metadata['emotion'], 'Neutral')

    @patch.object(Observer, 'pose')
    def test_process_frame_user_absent(self, mock_pose):
        """Test frame processing when no user is present."""
        # Mock MediaPipe to return no landmarks
        mock_pose.process.return_value.pose_landmarks = None

        dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        metadata = self.observer.process_frame(dummy_frame)

        self.assertIsNotNone(metadata)
        self.assertFalse(metadata['presence'])
        self.assertEqual(metadata['posture'], 'Unknown')
        self.assertEqual(metadata['emotion'], 'Unknown')

    def test_event_firing_on_state_change(self):
        """Test that events are fired only when the state changes."""
        mock_callback_arrived = MagicMock()
        mock_callback_left = MagicMock()
        mock_callback_posture = MagicMock()

        bus.subscribe("vision.user.arrived", mock_callback_arrived)
        bus.subscribe("vision.user.left", mock_callback_left)
        bus.subscribe("vision.posture.bad", mock_callback_posture)

        # Initial state: Not present
        self.observer.last_presence = False

        # 1. User arrives
        metadata1 = {"presence": True, "posture": "Sitting", "emotion": "Neutral"}
        self.observer.update_state_and_publish_events(metadata1)
        mock_callback_arrived.assert_called_once()
        mock_callback_left.assert_not_called()
        self.assertTrue(self.observer.last_presence)

        # 2. User still present, no change
        mock_callback_arrived.reset_mock()
        self.observer.update_state_and_publish_events(metadata1)
        mock_callback_arrived.assert_not_called()

        # 3. User starts slouching
        metadata2 = {"presence": True, "posture": "Slouching", "emotion": "Neutral"}
        self.observer.update_state_and_publish_events(metadata2)
        mock_callback_posture.assert_called_once_with(new_posture="Slouching")
        self.assertEqual(self.observer.last_posture, "Slouching")

        # 4. User leaves
        metadata3 = {"presence": False, "posture": "Unknown", "emotion": "Unknown"}
        self.observer.update_state_and_publish_events(metadata3)
        mock_callback_left.assert_called_once()
        self.assertFalse(self.observer.last_presence)

if __name__ == '__main__':
    unittest.main()
```