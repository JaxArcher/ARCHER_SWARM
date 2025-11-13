# ARCHER: Advanced Responsive Computing Helper & Executive Resource

**Project Root:** `~/ARCHER_SWARM` (Mapped to `D:\ARCHER_SWARM`)
**Hardware:** NVIDIA RTX 5080 (16GB), 128GB RAM, 10TB Storage
**Owner:** Col
**Timeline:** Phase-Driven (Continuous Deployment)

---

## 1. Core Technical Specifications

### Voice & Interaction (The "Senses")
* **Pipeline:** `openWakeWord` (Gate) → VAD (Gate) → STT (Faster-Whisper).
  *Always listening, but only processing after wake word.*
* **STT (Faster-Whisper, GPU):**
  * Implementation: Faster-Whisper (CTranslate2) with CUDA.
  * Config via env:
    - `FAST_WHISPER_MODEL` (e.g., `base.en`)
    - `FAST_WHISPER_DEVICE` (e.g., `cuda`)
    - `FAST_WHISPER_COMPUTE_TYPE` (e.g., `float16`)
* **Voice Auth:** Biometric verification required for sensitive tools.
  **Session Policy:** Resets after 10s silence.
* **Fast Response:**
  * **Streaming TTS:** **IndexTTS** (Primary) with sentence-level streaming.
  * **Fillers:** Emotive sounds ("Hmm...", "Let me see...") triggered if latency >600ms.
  * **Barge-In:** User speech stops TTS in <150ms via low-latency VAD.
* **GUI:** PyVista 3D Orb reacting to Listen/Think/Speak states. Live captioning.

### Intelligence & Orchestration (The "Brain")
* **Orchestrator:** Agents are not siloed; they share context via Vector Memory.
* **Personality Engine:**
  * ARCHER must develop a unique, evolving persona.
  * Not robotic; demonstrates Emotional Intelligence (EI), adapting tone/style to the user's mood.
* **User Profiling:**
  * Continuous construction of a deep user profile (Preferences, Habits, Health, Goals) based on interaction and observation.
* **Model Router & .env Roles:**
  * Per-request model selection via explicit roles:
    - **Triage Model** – quick routing / initial interpretation `TRIAGE_MODEL`
    - **Assistant Model** – general reasoning / everyday tasks `ASSISTANT_MODEL`
    - **Proactive Model** – background / Observer-driven prompts `PROACTIVE_MODEL`
    - **Verification Model** – conservative checker for critical actions `VERIFICATION_MODEL`
* **Verifier Independence:**
  * Critical actions (finance, system changes, external calls) must be checked by a **separate model family** from the one that proposed them (e.g., DeepSeek verifying LLaMA), with `temperature ≤ 0.2`.
* **Memory Matrix (4-Tier):**
  * **Short-Term:** Context Window.
  * **Long-Term:** Vector DB (semantic facts).
  * **Episodic:** Time-series logs of events and conversations (redacted PII).
  * **Semantic:** Knowledge graph of concepts and world model.

### Security, Observer Policy & Infrastructure
* **Local-First:** Hard kill-switch for external calls.
  *External access must be explicitly enabled by the user.*
* **Privacy Schedules:** Auto-mute / reduced logging during configured times.
* **Observer Logging Policy:**
  * Default: store **derived features** (events, embeddings, labels), not raw AV streams.
  * Raw video/audio capture only when explicitly enabled.
  * Sensitive logs (emotion, health, financial behavior) are redacted/anonymized where possible.
* **Computer Control:**
  * Direct OS control (Mouse/Keyboard/Shell).
  * **Hard Verbal HALT Failsafe:** Immediate stop command (e.g., “ARCHER HALT”) that cancels all active actions and queued OS commands.
* **Remote Access:**
  * Secure access via Smartphone / remote device (WireGuard/ZeroTier) when away from home.
* **Audit:**
  * Sensitive actions (file operations, network calls, trades, system changes) logged with redaction.

---

## 2. Specialist Agent Roster

* **Assistant:** SOTA assistant functions. Context-aware reminders, local activity search, email/text monitoring & drafting (with user approval).
* **Therapist:** Proactive behavioral monitoring.
  * Monitors habits/behaviors via Passive Observation.
  * **Proactive Check-ins:** Initiates natural conversations ("You seem quiet today, everything okay?") based on mood analysis.
* **Trainer:** Health & Fitness.
  * Visual nutrition tracking (via Webcam) and exercise prompting.
  * Interventions if nutrition goes “off rails.”
  * Prompts micro-workouts (pushups, stretches) throughout the day.
* **Stock Expert:** Financial Advisor.
  * Real-time market monitoring & portfolio tracking.
  * Proactive alerts on user-defined assets and thresholds.
  * Must always pass through Verifier + 2FA before trades/transactions.
* **R&D:** Self-Improvement & External Knowledge.
  * Monitors AI innovations (ArXiv, HuggingFace).
  * Maintains local RAG index of AI papers and **current world news** (scheduled ingestion).
  * Proposes changes via sandboxed design docs.
* **Observer:** The "Eyes & Ears".
  * **Continuous Passive Monitoring** of Webcam and Mic (when enabled) to build User Profile and Environmental Model.

---

## 3. The Swarm Architecture (Hybrid)

* **Orion (PM – Claude):** Roadmap planning, delegation, state management. **No bulk coding.**
* **Argus (Auditor – Claude):** Security reviews, architectural enforcement. Compares dual dev outputs.
* **Vesta (QC – Gemini/Codex):** Test plan generation and execution.
* **Dev-A/B (Builders – Gemini/Local):** High-throughput feature implementation. Dual-dev workflow.
* **Dev-ML (Specialist – OpenCode):** Vision, RAG, Memory, and ML-heavy components.

---

## 4. Implementation Roadmap

### 🔴 PHASE 1: FOUNDATION
**Goal:** Always-listening conversational core with 4-tier memory.
* **Sprint 1.1:** Wake Word (openWakeWord) & Background Loop.
* **Sprint 1.2:** Voice Auth (pyannote/SpeechBrain) + Session Logic.
* **Sprint 1.3:** Streaming TTS (**IndexTTS**) + Filler Audio ("Hmm...").
* **Sprint 1.4:** Interruption (VAD Barge-in <150ms).
* **Sprint 1.5:** Semantic Memory (`semantic_profile.json` schema).
* **Sprint 1.6:** Profile Learning (Inference from conversation).
* **Sprint 1.7:** Integration & Performance (<1s latency).
* **Sprint 1.8:** UX Polish (3D Orb, Sound FX).

### 🟠 PHASE 2: OBSERVATION
**Goal:** Computer Vision & Proactive Agents.
* **Sprint 2.1:** Passive Observation Pipeline (Continuous Webcam/Mic monitoring).
* **Sprint 2.2:** Pose/Activity/Emotion Detection (MediaPipe/DeepFace).
* **Sprint 2.3:** Therapist Core (Habit monitoring & Personality Engine).
* **Sprint 2.4:** Proactive Triggers (Context-aware nudges & Check-ins).
* **Sprint 2.5:** Trainer: Nutrition (Vision-based food log).
* **Sprint 2.6:** Trainer: Exercise (Sedentary alerts, Form checks).

### 🟡 PHASE 3: INTELLIGENCE
**Goal:** Expert Agents & Self-Improvement.
* **Sprint 3.1:** Finance: APIs & Portfolio Tracking.
* **Sprint 3.2:** Finance: Technical Analysis & Risk Policy.
* **Sprint 3.3:** R&D: ArXiv/HuggingFace/News Watcher + Local RAG.
* **Sprint 3.4:** R&D: Self-Analysis & Sandbox Proposals.
* **Sprint 3.5:** Consolidation Agent (Nightly Learning/Memory Merging).
* **Sprint 3.6:** Quality Gates (Verifier Loop).

### 🟢 PHASE 4: EXTENSION
**Goal:** Remote Access, Drone, Smart Home, and Future AR.
* **Sprint 4.1:** Remote Access (Web Interface & Secure Tunnel).
* **Sprint 4.2:** Security Hardening (API Keys, Rate Limits).
* **Sprint 4.3:** Drone Integration (Video feed analysis & Control).
* **Sprint 4.4:** Smart Home (Home Assistant) & Comms (Gmail/Text).
* **Sprint 4.5:** Computer Control Polish (Full OS Agency).
* **Sprint 4.6:** Optional: AR/AI Glasses integration.
* **Sprint 4.7:** Final Polish & Launch v1.0.

---

## 5. Development Workflow (Dual-Dev / Critical Audit)

ARCHER development must follow a strict, multi-stage workflow for substantive tasks:

1.  **Spec First:** Orion writes a task spec in `tasks/backlog/`.
2.  **Dual-Developer Implementation:** Two Dev agents (Dev-A1/A2) write independent draft solutions.
3.  **Argus Audit:** Argus reviews both drafts, checks compliance, and recommends a merge.
4.  **Merge & Revision:** One Dev agent merges the best ideas into a final version.
5.  **Vesta QC:** Vesta generates and runs a test plan.
6.  **Integration:** Only after **Argus = OK** and **Vesta = PASS** can code be merged.

---

## 6. Operational Rules (For Agents)

1.  **The Database:** `project_state.json` is the single source of truth.
2.  **Write Access:** Only `scripts/archer_cli.py` may modify state.
3.  **Control Blocks:** Agents must emit blocks to request changes:
    ```archer-control
    action: advance_task
    task_id: T001
    new_status: dev_in_progress
    assign_to: [Dev-A1, Dev-A2]
    ```
4.  **Risk Policy:** No financial trades without 2FA. No external calls without user enablement.
5.  **HALT Failsafe:** All agents must honor a verbal HALT command immediately.