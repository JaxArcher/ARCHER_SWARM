```markdown
# Vision Analytics Engine (Pose & Emotion) Implementation Plan

## Overview
Implement the `VisionAnalyzer` class to analyze video frames in real-time, detecting the user's **Posture** (using MediaPipe) and **Emotion** (using DeepFace) without persisting images.

## Implementation Details

### 1. Analytics Module
**Location:** `src/vision/analytics.py`

**Core Responsibilities:**
- Accept a standard OpenCV frame (numpy array).
- **Pose Detection:** Use `mediapipe.solutions.pose` to detect landmarks.
  - Logic: Utilize multiple landmarks to determine posture. Calculate the horizontal distance between the ear and shoulder midpoint to detect "Slouching."
- **Emotion Detection:** Use `deepface.analyze` (with `actions=['emotion']`) to get dominant emotion.
  - Implement a mapping function to translate DeepFace's output to the specified emotion categories.
- **Optimization:** Run analysis every 1-2 seconds to conserve GPU resources.

### 2. Data Structure
Return a structured object (Pydantic model or Dict) for the Event Bus:
```python
{
    "timestamp": float,
    "user_present": bool,
    "posture_status": "good" | "slouching" | "unknown",
    "emotion": "neutral" | "happy" | "stressed",
    "confidence": float
}
```

### 3. Integration
- Update: `src/vision/observer.py`
- Import the `VisionAnalyzer` class.
- Pass frames to it asynchronously to avoid blocking the video feed.

### 4. Dependencies
- `mediapipe` (already installed or needs install)
- `deepface` (needs install)
- `tf-keras` (dependency for DeepFace)

### 5. Class Design
Implement `VisionAnalyzer` class:
- **Initialization:** Load MediaPipe and DeepFace models once.
- **State Management:** Maintain `last_analysis_time` to control analysis frequency.

### 6. Testing
- **Location:** `tests/test_analytics.py`
- Use static image files for deterministic testing.
- Include examples of good posture, slouching posture, and various facial expressions.

## Deliverables
- `src/vision/analytics.py`
- Updated `src/vision/observer.py`
- `tests/test_analytics.py`

## Action Plan
- Implement the refined specification focusing on precise emotion/posture logic.
- Ensure the class-based analyzer manages state efficiently.
- Develop a robust test suite using static images.

**Assigned Developer:** Dev-B1
```