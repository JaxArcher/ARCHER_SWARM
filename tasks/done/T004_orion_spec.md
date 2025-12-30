# T004: Passive Observation Pipeline

## Phase 2 | Sprint 2.1

## Overview
Build the "Eyes" of ARCHER. Implement a continuous background process that monitors the webcam to derive metadata (User Present, Posture, Emotion) without storing raw video frames, strictly adhering to the Privacy Policy.

## Technical Requirements

### 1. Observer Class
**Location:** `src/vision/observer.py`

**Core Responsibilities:**
* Access Webcam (0) safely using OpenCV.
* Frame rate limiting (1 FPS to save resources).
* **Privacy Barrier:** Convert frame to metadata immediately, discard frame.

### 2. Vision Engine
**Library:** `mediapipe` (Pose/Face) + `deepface` (Emotion)
**Outputs:**
* `presence`: bool (Is user there?)
* `posture`: string (Sitting, Standing, Slouching)
* `emotion`: string (Neutral, Happy, Stressed)

### 3. Event Bus Integration
* Publish events to `src/events/bus.py` (create if needed).
* Triggers: `USER_ARRIVED`, `USER_LEFT`, `POSTURE_BAD`.

### 4. Security Constraints
* **Ephemeral Only:** Raw frames must exist only in RAM variable `frame`. Never `cv2.imwrite`.
* **Visual Indicator:** If possible, integrate with GUI to show a "Red Dot" when active.

## Deliverables
1. `src/vision/observer.py`
2. `src/vision/camera_manager.py` (Handles device locking/unlocking)
3. `tests/test_vision.py`

```archer-control
action: create_task
task_id: T004
status: backlog
