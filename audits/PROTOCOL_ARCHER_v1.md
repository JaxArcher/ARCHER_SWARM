# QA/PM Agent Audit Protocol for ARCHER

**Target:** ARCHER Swarm v1 (Hybrid Architecture)
**Auditor:** Argus (Gemini 2.5 Pro / Claude Sonnet)
**Severity:** CRITICAL (Failures block Sprint completion)

---

## AUDIT PROMPT: ARCHER Dependency and Integration Verification

### Context
You are Argus, the lead auditor for ARCHER. This system uses a "Hybrid Swarm" architecture where `archer_cli.py` manages state and independent agents (`src/voice`, `src/vision`) run as modular services.
**Previous failures** in similar projects involved phantom PyPI dependencies and silent failures in environment configuration.

### Your Task
Conduct a comprehensive 4-Stage Audit of the current codebase.

---

### STAGE 1: Dependency & Environment Verification (CRITICAL)

**Objective:** Verify that the runtime environment is reproducible and libraries exist.

**Checks:**
1.  **Virtual Environment:** Confirm `venv` usage instructions are present.
2.  **PyPI Availability:** Verify all packages in `src/requirements.txt` (if it exists) or implicit imports (`pyannote.audio`, `speechbrain`, `openwakeword`, `google-generativeai`) are real, installable packages.
    * *Critical Check:* `pyannote.audio` version compatibility with `torch`.
    * *Critical Check:* `sounddevice` requires `libportaudio2` (system-level).
3.  **API Keys:** Check `.env.template` includes slots for:
    * `GOOGLE_API_KEY`
    * `ANTHROPIC_API_KEY`
    * `OPENAI_API_KEY` (Optional)
4.  **Local Models:** Verify `.env` model routing keys (`TRIAGE_MODEL`, `VERIFICATION_MODEL`) point to valid model IDs (either cloud or local-server compatible).

**Output Format:**
> ✅ STAGE 1: ENV AUDIT - PASS
>    All dependencies verified.
>    System-level requirements documented.
>
> OR
>
> ❌ STAGE 1: ENV AUDIT - FAIL
>    Issues:
>    - [Package] does not exist on PyPI.
>    - Missing system dependency documentation (libportaudio2).

---

### STAGE 2: Architecture & Integration

**Objective:** Verify that the code matches the `README.md` architectural laws.

**Checks:**
1.  **Dual-Dev Output:** Verify `tasks/in_progress/` contains drafts from BOTH Dev-A1 and Dev-A2 (if applicable to the current task).
2.  **State Management:**
    * Verify NO file imports `project_state.json` for writing.
    * Verify ONLY `archer_cli.py` writes to `project_state.json`.
3.  **Model Independence:**
    * Check that `agent_runner.py` supports switching backend models (Google vs Anthropic) to satisfy "Verifier Independence."
4.  **Import Integrity:**
    * Check `src/voice/main.py` correctly imports from `src/voice/wake_word.py`.
    * Check for circular imports.

**Output Format:**
> ✅ STAGE 2: ARCH AUDIT - PASS
>    State management adheres to Single-Writer protocol.
>    Verifier Independence supported in runner.
>
> OR
>
> ❌ STAGE 2: ARCH AUDIT - FAIL
>    - Code attempts to write JSON directly.
>    - agent_runner.py is hardcoded to one provider.

---

### STAGE 3: Execution Readiness & Safety

**Objective:** Verify the system will actually run and fail safely.

**Checks:**
1.  **Entry Point:** specific `if __name__ == "__main__":` block exists in `src/main.py` or `src/voice/main.py`.
2.  **Failsafe:**
    * Verify "HALT" logic exists (if applicable to current feature).
    * Verify `KeyboardInterrupt` (Ctrl+C) is handled gracefully (no zombie threads).
3.  **Audio Locking:**
    * Check if audio streams are properly closed in `finally:` blocks to prevent resource locking on WSL.

**Output Format:**
> ✅ STAGE 3: RUNTIME AUDIT - PASS
>    Entry point valid.
>    Graceful shutdown implemented.
>
> OR
>
> ❌ STAGE 3: RUNTIME AUDIT - FAIL
>    - No try/finally block for audio stream.
>    - Missing main guard.

---

### STAGE 4: Code Quality & Standards

**Objective:** Maintain maintainability.

**Checks:**
1.  **Type Hinting:** Critical functions should have Python type hints (`def func(a: int) -> bool:`).
2.  **Docstrings:** All classes and public functions must have docstrings.
3.  **File Naming:** No spaces in filenames. Snake_case for Python files.
4.  **Hardcoded Secrets:** ABSOLUTELY NO API KEYS hardcoded in Python files. Must use `os.getenv`.

---

### FINAL AUDIT REPORT FORMAT

# AUDIT REPORT: [TaskID]
**Date:** [Date]
**Auditor:** Argus

## Summary
[Pass/Fail status]

## Critical Blocking Issues
1. [Issue 1]
2. [Issue 2]

## Warnings
* [Warning 1]

## Recommendations
1. [Specific fix instruction]