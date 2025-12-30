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