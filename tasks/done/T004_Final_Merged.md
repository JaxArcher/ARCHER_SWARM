Certainly! Below is the requested content in clean Markdown format:

---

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
```

---

**Report ID:** `ARGUS-T004-01`  
**Auditor:** Argus, Lead Security & Architecture Auditor  
**Date:** `YYYY-MM-DD`  
**Subject:** Critical Review of Task `T004` (Passive Observation Pipeline) Submissions from Dev-B1 and Dev-B2.

## 1. Executive Summary

This audit assesses two independent implementations of the Passive Observation Pipeline against the project's core specifications, with a focus on Security, Privacy, and Code Quality.

Both developers successfully delivered functional pipelines that adhere to the critical **Privacy Barrier** requirement of ephemeral frame processing. However, significant architectural differences exist that impact system stability and security.

- **Dev-B1** produced superior, robust utility components (`EventBus`, `CameraManager`). The use of a context manager for camera access is a highlight of quality and safety.
- **Dev-B2** delivered a superior `Observer` architecture by implementing it as a proper, interruptible background thread. This design is the only one of the two that correctly accommodates the mandatory **HALT Failsafe** security requirement.

**Recommendation:** A hybrid merge is required. The final implementation must use **Dev-B2's `Observer` threading model** combined with **Dev-B1's `CameraManager` and `EventBus`**.

## 2. Constraint Compliance Scorecard

The submissions are rated against the primary constraints defined in `README.md` and `T004`.

| Constraint | Dev-B1 | Dev-B2 | Assessment |
| :--- | :--- | :--- | :--- |
| **[Security] HALT Failsafe Compatibility** | 🔴 **FAIL** | ✅ **PASS** | Dev-B1's blocking `while True` loop cannot be safely interrupted. Dev-B2's use of `threading.Thread` with a `threading.Event` is the correct architecture for this requirement. This is a critical security finding. |
| **[Privacy] Ephemeral Frames** | ✅ **PASS** | ✅ **PASS** | Both submissions correctly process frames in-memory and discard them, with no calls to `cv2.imwrite` or other disk-writing functions. Both fully comply with the Privacy Barrier. |
| **[Privacy] Local-Only Processing** | ✅ **PASS** | ✅ **PASS** | Both implementations are entirely self-contained and make no external network calls. |
| **[Quality] Resource Management** | ✅ **PASS** | 🟡 **WARN** | Dev-B1's `CameraManager` uses a `with` statement (context manager), which guarantees the camera is released even if errors occur. Dev-B2's manual `acquire`/`release` pattern is more error-prone. |
| **[Quality] Modularity & Testability** | ✅ **PASS** | ✅ **PASS** | Both submissions provide good modularity and include comprehensive unit tests with appropriate mocks. |

## 3. Detailed Component Analysis

### 3.1. Event Bus (`src/events/bus.py`)

- **Dev-B1:** Provides a robust implementation with superior logging (`logging` module) and a more flexible `publish` method signature (`*args, **kwargs`). This is better suited for a complex system.
- **Dev-B2:** The implementation is thread-safe and functional. The defensive copy of the subscriber list during publishing is a minor advantage, but its use of `print()` for error handling is unsuitable for production.

**Verdict:** Dev-B1's implementation is of higher quality and should be adopted.

### 3.2. Camera Manager (`src/vision/camera_manager.py`)

- **Dev-B1:** Excellent implementation. The use of a singleton pattern combined with a context manager (`__enter__`, `__exit__`) is the gold standard for managing a shared, exclusive resource like a webcam. It is both safer and easier to use.
- **Dev-B2:** Functional but inferior design. It is not a true singleton and relies on the developer to manually call `release()`. This increases the risk of resource leaks, especially in the event of an unhandled exception within the main loop.

**Verdict:** Dev-B1's `CameraManager` is architecturally superior and must be used in the final version.

### 3.3. Observer (`src/vision/observer.py`)

- **Dev-B1:** The logic for state management and processing is sound. The "warm-up" for the DeepFace model is a thoughtful performance optimization. However, the core design flaw is the blocking `run()` method with a `while True` loop, which makes the process impossible to shut down cleanly and violates the HALT Failsafe principle.
- **Dev-B2:** The implementation as a subclass of `threading.Thread` is **correct**. Using a `threading.Event` to control the main loop allows for clean, immediate termination from any other part of the system. This directly supports the HALT Failsafe and is essential for system stability.

**Verdict:** Dev-B2's architectural approach is non-negotiable and must be adopted. The performance optimizations and event naming conventions from Dev-B1 should be merged into it.

### 3.4. Tests (`tests/test_vision.py`)

- **Dev-B1:** Well-structured tests covering the core logic.
- **Dev-B2:** Cleanly separates tests into classes per component. The conceptual `test_privacy_no_frames_written` is a good idea for enforcing architectural constraints.

**Verdict:** Both test suites are strong. They should be consolidated to cover the final merged code.

## 4. Actionable Merge Recommendation

To produce the final `T004` deliverable, the assigned developer must perform the following merge actions:

1. **Adopt from Dev-B1:**
   - `src/events/bus.py` (in its entirety).
   - `src/vision/camera_manager.py` (in its entirety).

2. **Adopt from Dev-B2:**
   - The core class structure of `src/vision/observer.py` (`class Observer(threading.Thread)`), including the `__init__`, `run`, and `stop` methods that use `threading.Event`.

3. **Integrate and Refactor:**
   - Modify the merged `Observer` to use Dev-B1's superior `CameraManager`. The main loop in `run()` should look like this:
     ```python
     with CameraManager() as cam:
         if not cam:
             # ... handle error ...
             return
         while self.running.is_set():
             success, frame = cam.get_frame()
             # ... rest of the loop ...
     ```
   - In the merged `Observer`, integrate Dev-B1's DeepFace model "warm-up" logic into the `__init__` method.
   - Adopt Dev-B1's event naming convention (e.g., `vision.user.arrived`, `vision.posture.bad`) for all `bus.publish` calls to ensure system-wide consistency.
   - Consolidate the test suites from both developers into a single `tests/test_vision.py` that fully covers the final, merged components.

This hybrid approach will result in a secure, robust, and privacy-compliant observation pipeline that adheres to all project specifications.

**Audit Status:** `PENDING MERGE`