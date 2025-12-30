```markdown
# Task: Vision Analytics Engine (Pose & Emotion)

## Overview
Extend the `Observer` class to analyze video frames in real-time. The system must detect the user's **Posture** (using MediaPipe) and **Emotion** (using DeepFace) without persisting images.

## Technical Requirements

### 1. Analytics Module
**Location:** `src/vision/analytics.py`

**Core Responsibilities:**
* Accept a standard OpenCV frame (numpy array).
* **Pose Detection:** Use `mediapipe.solutions.pose` to detect landmarks.
    * Logic: Check shoulder alignment vs. vertical axis to detect "Slouching."
* **Emotion Detection:** Use `deepface.analyze` (with `actions=['emotion']`) to get dominant emotion.
* **Optimization:** Run analysis only once every 1-2 seconds (not every frame) to save GPU.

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
* Update: `src/vision/observer.py`
* Import the new Analytics module.
* Pass frames to it asynchronously (don't block the video feed).

### 4. Dependencies
* `mediapipe` (already installed or needs install)
* `deepface` (needs install)
* `tf-keras` (dependency for DeepFace)

## Deliverables
* `src/vision/analytics.py`
* Updated `src/vision/observer.py`
* `tests/test_analytics.py`

## Code Snippet

```python
action: create_task
task_id: T006
status: backlog
```
```