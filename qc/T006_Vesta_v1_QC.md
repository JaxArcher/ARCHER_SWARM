# Test Suite: T006 - Vision Analytics Engine

**Suite ID:** `TS-T006`
**Component:** `src/vision/analytics.py` (`VisionAnalyzer` class)
**Tester:** Vesta (QC)
**Status:** Pending

---

## 1. Objective
To verify that the `VisionAnalyzer` class correctly processes video frames to detect user presence, posture, and emotion according to the specifications in `T006`. This suite also validates the analysis frequency control and the integrity of the output data structure.

## 2. Prerequisites
- `pytest` framework is installed.
- Dependencies (`opencv-python`, `mediapipe`, `deepface`, `tf-keras`) are installed.
- A set of static test images is available in a `tests/fixtures/` directory:
    - `good_posture_happy.jpg`: User with good posture, smiling face.
    - `slouching_stressed.jpg`: User slouching, with a sad or frowning face.
    - `good_posture_neutral.jpg`: User with good posture, neutral expression.
    - `no_user.jpg`: An image without any person.
    - `partial_occlusion.jpg`: An image where the user's face or shoulders are partially obscured.

---

## 3. Test Cases

### TC-T006-01: Class Initialization and Model Loading
- **Description:** Ensure the `VisionAnalyzer` class initializes successfully, loading the MediaPipe and DeepFace models without errors.
- **Test Steps:**
    1. Instantiate the `VisionAnalyzer` class: `analyzer = VisionAnalyzer()`.
- **Expected Result:**
    - The object is created without raising any exceptions.
    - Internal model attributes (`analyzer.pose_model`, etc.) are not `None`.

### TC-T006-02: Analysis of Frame with Good Posture and Happy Emotion
- **Description:** Verify correct detection of "good" posture and "happy" emotion from a test image.
- **Test Steps:**
    1. Create an instance of `VisionAnalyzer`.
    2. Load the `good_posture_happy.jpg` image as an OpenCV frame.
    3. Call `analyzer.analyze_frame(frame)`.
- **Expected Result:**
    - The method returns a dictionary.
    - `user_present` is `True`.
    - `posture_status` is `"good"`.
    - `emotion` is `"happy"`.
    - `confidence` is a float between `0.0` and `1.0`.
    - `timestamp` is a valid float.

### TC-T006-03: Analysis of Frame with Slouching Posture and Stressed Emotion
- **Description:** Verify correct detection of "slouching" posture and "stressed" emotion. The "stressed" category should correctly map from DeepFace outputs like 'sad', 'angry', or 'fear'.
- **Test Steps:**
    1. Create an instance of `VisionAnalyzer`.
    2. Load the `slouching_stressed.jpg` image.
    3. Call `analyzer.analyze_frame(frame)`.
- **Expected Result:**
    - The method returns a dictionary.
    - `user_present` is `True`.
    - `posture_status` is `"slouching"`.
    - `emotion` is `"stressed"`.

### TC-T006-04: Analysis of Frame with No User Present
- **Description:** Verify the system handles frames without a detectable person gracefully.
- **Test Steps:**
    1. Create an instance of `VisionAnalyzer`.
    2. Load the `no_user.jpg` image.
    3. Call `analyzer.analyze_frame(frame)`.
- **Expected Result:**
    - The method returns a dictionary where:
    - `user_present` is `False`.
    - `posture_status` is `"unknown"`.
    - `emotion` is `"unknown"`.
    - `confidence` is `0.0`.

### TC-T006-05: Analysis of Frame with Partial Occlusion
- **Description:** Verify the system returns "unknown" for posture or emotion if key landmarks are not visible.
- **Test Steps:**
    1. Create an instance of `VisionAnalyzer`.
    2. Load the `partial_occlusion.jpg` image.
    3. Call `analyzer.analyze_frame(frame)`.
- **Expected Result:**
    - The method returns a dictionary.
    - `user_present` is `True`.
    - `posture_status` is `"unknown"` (if shoulders/ears are not clear).
    - `emotion` is `"unknown"` (if the face is not clear).

### TC-T006-06: Analysis Frequency Throttling
- **Description:** Ensure the analysis is only performed once within the specified 1-2 second interval to conserve resources.
- **Test Steps:**
    1. Create an instance of `VisionAnalyzer` with an interval of 2 seconds.
    2. Load the `good_posture_neutral.jpg` image.
    3. Call `analyzer.analyze_frame(frame)` and store the result.
    4. Immediately call `analyzer.analyze_frame(frame)` a second time.
- **Expected Result:**
    - The first call returns a full analysis dictionary.
    - The second call returns `None`, indicating the analysis was skipped due to the time interval.

### TC-T006-07: Output Data Structure Validation
- **Description:** Confirm that the output dictionary consistently matches the required schema on a successful analysis.
- **Test Steps:**
    1. Create an instance of `VisionAnalyzer`.
    2. Load `good_posture_neutral.jpg`.
    3. Call `analyzer.analyze_frame(frame)` and get the result.
- **Expected Result:**
    - The result is a dictionary.
    - It contains exactly five keys: `"timestamp"`, `"user_present"`, `"posture_status"`, `"emotion"`, `"confidence"`.
    - The value types are correct: `float`, `bool`, `str`, `str`, `float`.
    - The `posture_status` value is one of `"good"`, `"slouching"`, or `"unknown"`.
    - The `emotion` value is one of `"happy"`, `"neutral"`, `"stressed"`, or `"unknown"`.