# AUDIT REPORT: T005 - Streaming TTS & Conversational Fillers

**Auditor:** Argus, Lead Security & Architecture Auditor
**Date:** `CURRENT_DATE`
**Status:** **ACTION REQUIRED**

---

## 1. Executive Summary

Both developers have submitted functional implementations for the streaming TTS task.

*   **Dev-A1's submission** is a robust, security-conscious, and compliant implementation. Its strengths are in its strict adherence to privacy principles, comprehensive state management, and robust input handling. However, its audio playback architecture introduces unnecessary latency by blocking on each sentence.

*   **Dev-A2's submission** features a high-performance, true streaming architecture (producer-consumer) that is architecturally superior for low-latency playback. However, it contains a **critical privacy violation** by using a network-based service (`gTTS`) for filler generation, directly contravening the project's "Local-First" mandate.

**Verdict:** Neither submission is ready for direct integration. A merge is required. Dev-A1's implementation shall serve as the foundation due to its compliance and structural integrity. The high-performance streaming pattern from Dev-A2 must be integrated into Dev-A1's framework to meet performance requirements.

---

## 2. Detailed Compliance Review

### 2.1. Security Analysis

**Constraint:** Hard Verbal HALT Failsafe (`stop()` method implementation).

*   **Dev-A1 (PASS):** The `stop()` method is excellent. It uses `sd.stop()`, a global, immediate halt to all audio playback, which is precisely the behavior required for a system-wide failsafe. The state management (`STOPPING`), event signaling, and thread cleanup are robust and defensive.
*   **Dev-A2 (PASS):** The `stop()` method is well-implemented for its context, correctly using `stream.abort()` and an event to terminate the producer thread. While effective, Dev-A1's use of the global `sd.stop()` is marginally superior for an unconditional system HALT.

**Conclusion:** Both are strong, but Dev-A1's implementation is slightly more aligned with the "immediate, brutal stop" philosophy of the HALT command.

### 2.2. Privacy Analysis

**Constraint:** Local-First principle; no unauthorized external network calls.

*   **Dev-A1 (PASS):** Fully compliant. The placeholder filler generation utility uses `numpy` and `scipy` to create audio data locally. No network activity is introduced. This is the correct approach.
*   **Dev-A2 (CRITICAL FAIL):** Non-compliant. The `generate_fillers_if_needed` function uses `gTTS`, which is a client for the Google Text-to-Speech API. This constitutes an unauthorized external network call, violating a core project tenet. This introduces a significant privacy risk and is unacceptable.

**Conclusion:** Dev-A2's implementation is disqualified on privacy grounds. The use of any network-dependent service for a local-first feature is a critical failure.

### 2.3. Code Quality & Architectural Review

**Constraint:** IndexTTS primary, streaming, non-blocking, robust error handling.

| Feature / Aspect | Dev-A1 (Modular & Robust) | Dev-A2 (High-Performance) | Argus Assessment |
| :--- | :--- | :--- | :--- |
| **README Compliance** | | | |
| **IndexTTS Priority** | ✅ Correct fallback logic | ✅ Correct fallback logic | **Tie.** Both are compliant. |
| **Streaming Pipeline** | ⚠️ **Partial.** Blocks playback per-sentence (`sd.wait()`), preventing concurrent synthesis/playback. | ✅ **Superior.** True producer-consumer pattern using a `queue` and `RawOutputStream` for minimal latency. | **Dev-A2** has the architecturally correct solution for performance. |
| **Input Handling** | ✅ **Robust.** Explicitly splits incoming text chunks into sentences using regex. | ❌ **Brittle.** Assumes the text iterator yields perfectly formed sentences, which is not guaranteed. | **Dev-A1** is more resilient to real-world LLM output streams. |
| **Filler Implementation** | ✅ **Excellent.** Pre-loads audio into RAM for lowest latency. `is_playing` flag prevents overlap. | ⚠️ **Sub-optimal.** Loads audio from disk on every play call, adding I/O latency. | **Dev-A1** has the superior design. |
| **State Management** | ✅ **Excellent.** Uses a `TTSState` enum to prevent race conditions and illegal state transitions. | ❌ **Minimal.** Relies primarily on thread state and events, which is less explicit and potentially less safe. | **Dev-A1**'s design is more robust for a complex, asynchronous component. |
| **Unit Testing** | ✅ **Excellent.** Comprehensive tests using `unittest.mock` to isolate dependencies. | ✅ **Excellent.** Well-structured tests that validate the core threading logic effectively. | **Tie.** Both developers demonstrated strong testing practices. |

---

## 3. Audit Verdict & Action Plan

Dev-A1's submission is the compliant and structurally superior candidate, but it fails to meet the low-latency performance goal due to its simplistic playback loop. Dev-A2's core streaming logic is excellent but is part of an otherwise non-compliant and less robust implementation.

**Action:** A merge is mandated.

1.  **Assign Task:** Assign the merge task to **Dev-A1**.
2.  **Base Code:** Use `T005_DevA1_Draft.md` as the starting point. All files from Dev-A1 should be retained (`fillers.py`, `tts.py`, `tests/test_tts.py`).
3.  **Integrate Performance Model:** Dev-A1 must refactor `src/voice/tts.py` to replace the `_speech_pipeline` and `_synthesize_and_play` methods. The new implementation must incorporate the superior producer-consumer architecture from Dev-A2's `_synthesis_producer` and `speak_stream` methods, including the use of `queue.Queue` and `sounddevice.RawOutputStream`.
4.  **Preserve Robustness:** During the merge, Dev-A1 must ensure the following are preserved:
    *   The `TTSState` enum for state management.
    *   The robust sentence-splitting logic for input handling.
    *   The global `sd.stop()` call within the `stop()` method.
5.  **Final Review:** The merged code must be submitted for a final audit by Argus before it can proceed to Vesta for QC.

This hybrid approach will result in a final deliverable that is secure, private, robust, *and* performant, meeting all project requirements.

---
```archer-control
action: update_task
task_id: T005
new_status: changes_requested
assign_to: [Dev-A1]
comment: "Audit complete. Dev-A1's submission is the compliant baseline but lacks a true streaming architecture. Dev-A2's submission has a superior streaming model but a critical privacy violation (gTTS). **Action:** Dev-A1 is to merge the high-performance producer-consumer pattern from Dev-A2's `tts.py` into their own robust, compliant framework. See audit report for detailed instructions."
```