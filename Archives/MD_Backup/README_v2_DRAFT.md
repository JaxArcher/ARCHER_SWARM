# ARCHER: Advanced Responsive Computing Helper & Executive Resource

**Project Root:** `~/ARCHER_SWARM` (Mapped to `D:\ARCHER_SWARM`)
**Hardware:** NVIDIA RTX 5080 (16GB), 128GB RAM, 10TB Storage
**Owner:** Col
**Timeline:** Phase-Driven (Continuous Deployment)
**Build System:** Multi-Agent Swarm (Claude + Gemini)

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
  * Critical actions (finance, system changes, external calls) must be checked by a **separate model family** from the one that proposed them (e.g., Gemini verifying Claude, or vice versa), with `temperature ≤ 0.2`.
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
  * **Hard Verbal HALT Failsafe:** Immediate stop command (e.g., "ARCHER HALT") that cancels all active actions and queued OS commands.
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
  * Interventions if nutrition goes "off rails."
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

## 3. The Swarm Architecture (Multi-Agent + Multi-Model)

### 3.1 Build Swarm (Development Team)

ARCHER is built by a **hybrid swarm** of AI agents using multiple model families for diversity and verifier independence.

| Agent | Model | Role | Specialty |
|-------|-------|------|-----------|
| **Orion** | Claude Opus/Sonnet | Project Manager | Planning, delegation, state management |
| **Dev-A1** | Claude Sonnet | Lead Developer | Architecture, complex logic, integration |
| **Dev-A2** | Gemini Pro 2.0 | Performance Dev | Optimization, GPU code, ML pipelines |
| **Dev-ML** | Gemini Pro 2.0 | ML Specialist | Vision models, RAG, embeddings |
| **Argus** | Claude Opus | Security Auditor | Critical review, threat modeling, compliance |
| **Vesta** | Gemini Flash 2.0 | QC Engineer | Test generation, CI/CD, benchmarking |
| **Athena** | Claude Sonnet | Integration Lead | Merge implementations, resolve conflicts |

**Key Principles:**
* **Model Diversity:** Claude (reasoning/architecture) + Gemini (speed/optimization)
* **Parallel Teams:** Multiple teams work on different phases simultaneously
* **Cross-Model Verification:** Argus uses Gemini to verify Claude code (and vice versa)
* **Cost Optimization:** Use Gemini Flash for testing (fast, cheap)

### 3.2 Team Structure

**Team Alpha (Voice & Audio):** Dev-A1 (Claude) + Dev-A2 (Gemini)
* Phase 1: Wake word, auth, TTS, barge-in

**Team Beta (Vision & Observation):** Dev-ML (Gemini) + Dev-A1 (Claude)
* Phase 2: Camera, pose, emotion, proactive agents

**Team Gamma (Intelligence & Memory):** Dev-A2 (Gemini) + Dev-ML (Gemini)
* Phase 3: RAG, finance, R&D, consolidation

**Integration Team:** Athena (Claude)
* Continuous integration, conflict resolution

**Quality Assurance:** Vesta (Gemini Flash)
* Continuous testing, performance benchmarks

---

## 4. Implementation Roadmap

### 🔴 PHASE 1: FOUNDATION
**Goal:** Always-listening conversational core with 4-tier memory.
**Team:** Alpha (Dev-A1 + Dev-A2)

* **Sprint 1.1:** Wake Word (openWakeWord) & Background Loop.
* **Sprint 1.2:** Voice Auth (SpeechBrain) + Session Logic.
* **Sprint 1.3:** Streaming TTS (**IndexTTS**) + Filler Audio ("Hmm...").
* **Sprint 1.4:** Interruption (VAD Barge-in <150ms).
* **Sprint 1.5:** Semantic Memory (`semantic_profile.json` schema).
* **Sprint 1.6:** Profile Learning (Inference from conversation).
* **Sprint 1.7:** Integration & Performance (<1s latency).
* **Sprint 1.8:** UX Polish (3D Orb, Sound FX).

### 🟠 PHASE 2: OBSERVATION
**Goal:** Computer Vision & Proactive Agents.
**Team:** Beta (Dev-ML + Dev-A1)

* **Sprint 2.1:** Passive Observation Pipeline (Continuous Webcam/Mic monitoring).
* **Sprint 2.2:** Pose/Activity/Emotion Detection (MediaPipe/DeepFace).
* **Sprint 2.3:** Therapist Core (Habit monitoring & Personality Engine).
* **Sprint 2.4:** Proactive Triggers (Context-aware nudges & Check-ins).
* **Sprint 2.5:** Trainer: Nutrition (Vision-based food log).
* **Sprint 2.6:** Trainer: Exercise (Sedentary alerts, Form checks).

### 🟡 PHASE 3: INTELLIGENCE
**Goal:** Expert Agents & Self-Improvement.
**Team:** Gamma (Dev-A2 + Dev-ML)

* **Sprint 3.1:** Finance: APIs & Portfolio Tracking.
* **Sprint 3.2:** Finance: Technical Analysis & Risk Policy.
* **Sprint 3.3:** R&D: ArXiv/HuggingFace/News Watcher + Local RAG.
* **Sprint 3.4:** R&D: Self-Analysis & Sandbox Proposals.
* **Sprint 3.5:** Consolidation Agent (Nightly Learning/Memory Merging).
* **Sprint 3.6:** Quality Gates (Verifier Loop).

### 🟢 PHASE 4: EXTENSION
**Goal:** Remote Access, Drone, Smart Home, and Future AR.
**Team:** All teams converge

* **Sprint 4.1:** Remote Access (Web Interface & Secure Tunnel).
* **Sprint 4.2:** Security Hardening (API Keys, Rate Limits).
* **Sprint 4.3:** Drone Integration (Video feed analysis & Control).
* **Sprint 4.4:** Smart Home (Home Assistant) & Comms (Gmail/Text).
* **Sprint 4.5:** Computer Control Polish (Full OS Agency).
* **Sprint 4.6:** Optional: AR/AI Glasses integration.
* **Sprint 4.7:** Final Polish & Launch v1.0.

---

## 5. Development Workflow (Multi-Agent)

### 5.1 Standard Task Lifecycle

1. **Spec Creation (Orion)**
   - Create detailed spec in `tasks/backlog/`
   - Define success criteria, dependencies, deliverables

2. **Parallel Implementation (Dev-A1 + Dev-A2/Dev-ML)**
   - Assign to mixed-model team (Claude + Gemini)
   - Dev-A1 focuses on architecture
   - Dev-A2/Dev-ML focuses on performance/ML

3. **Cross-Model Audit (Argus)**
   - Argus (Claude) reviews both implementations
   - Uses Gemini to verify Claude-generated code
   - Uses Claude to verify Gemini-generated code
   - Writes comprehensive audit report

4. **Integration (Athena)**
   - Merges best elements from both implementations
   - Resolves conflicts
   - Ensures consistency with codebase

5. **QC & Testing (Vesta)**
   - Auto-generates comprehensive test suite
   - Runs unit, integration, performance tests
   - Reports bugs/failures

6. **Completion**
   - Only after **Argus = OK** and **Vesta = PASS**
   - Mark task as done, archive spec

### 5.2 Invoking Gemini Agents

**Via CLI:**
```bash
# Delegate to Gemini for implementation
gemini -p "You are Dev-A2 on the ARCHER project.
Read the spec at tasks/in_progress/T004_orion_spec.md
Implement with focus on GPU optimization and low latency.
Output code to tasks/in_progress/T004_dev_a2_draft/"

# Vesta generates tests
gemini -p "You are Vesta, QC engineer.
Read spec at T004 and implementation at src/voice/voice_auth.py
Generate comprehensive pytest test suite at tests/test_voice_auth.py"
```

**Via Script:**
```bash
# Automated delegation
python3 scripts/multi_assign.py --task T004 --devs Dev-A1:claude Dev-A2:gemini

# Automated cross-review
python3 scripts/cross_review.py --task T004 --auditor Argus

# Automated QC
python3 scripts/auto_qc.py --task T004 --generator Vesta
```

---

## 6. Operational Rules (For Agents)

1. **The Database:** `project_state.json` is the single source of truth.
2. **Write Access:** Only `scripts/archer_cli.py` may modify state.
3. **Control Blocks:** Agents must emit blocks to request changes:
   ```archer-control
   action: advance_task
   task_id: T001
   new_status: in_progress
   assign_to: [Dev-A1:claude, Dev-A2:gemini]
   ```
4. **Verifier Independence:** Critical code from Model Family A must be verified by Model Family B.
5. **Risk Policy:** No financial trades without 2FA. No external calls without user enablement.
6. **HALT Failsafe:** All agents must honor a verbal HALT command immediately.

---

## 7. Dependencies & Installation

### 7.1 System Requirements
* **OS:** Ubuntu 22.04 / WSL2 (Windows 11)
* **Python:** 3.11+ (3.11 recommended for best AI/ML compatibility)
* **CUDA:** 12.4+ (for RTX 5080)
* **RAM:** 16GB minimum, 32GB+ recommended
* **Storage:** 50GB for models + data

### 7.2 Installation

```bash
# Clone repository
git clone https://github.com/yourusername/ARCHER_SWARM.git
cd ARCHER_SWARM

# Create virtual environment (Python 3.11 recommended)
python3.11 -m venv venv
source venv/bin/activate  # Linux/WSL
# or: venv\Scripts\activate  # Windows

# Install PyTorch with CUDA 12.4
pip install torch==2.2.0+cu124 torchaudio==2.2.0+cu124 --index-url https://download.pytorch.org/whl/cu124

# Install Phase 1 dependencies
pip install -r requirements_phase1.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys and settings

# Initialize project state
python3 scripts/archer_cli.py init
```

### 7.3 Key Dependencies (Phase 1)
* torch ≥2.2.0 (CUDA 12.4)
* speechbrain ≥0.5.16
* openwakeword ≥0.6.0
* faster-whisper ≥1.0.0
* sounddevice ≥0.4.6
* webrtcvad ≥2.0.10
* numpy, scipy, soundfile

**See:** `audits/SYSTEM_AUDIT_Dependencies_MultiAgent.md` for full dependency analysis.

---

## 8. Project Management Commands

### 8.1 archer_cli.py Usage

```bash
# Initialize project
python3 scripts/archer_cli.py init

# Create new task
python3 scripts/archer_cli.py new-task --title "Wake Word Detection" --phase 1

# Advance task status
python3 scripts/archer_cli.py advance --task T001 --status in_progress --assign Dev-A1 Dev-A2

# View project status
python3 scripts/archer_cli.py status
```

### 8.2 Gemini Integration Commands

```bash
# Invoke Gemini for development
gemini -p "$(cat tasks/in_progress/T004_orion_spec.md)

You are Dev-A2. Implement the above spec."

# Gemini for testing
gemini -p "Generate pytest tests for src/voice/voice_auth.py"
```

---

## 9. Security & Privacy

### 9.1 API Key Management
* Store all API keys in `.env` (never commit to git)
* Use separate keys for development vs. production
* Rotate keys monthly

### 9.2 Data Privacy
* Voice profiles stored locally only (no cloud upload)
* Logs redacted for PII
* Observer mode requires explicit user consent
* Privacy schedules: auto-disable during configured times

### 9.3 Verifier Independence
* Financial operations: Claude proposes, Gemini verifies (or vice versa)
* System changes: Cross-model verification required
* External API calls: Dual-model approval

---

## 10. Roadmap Status

| Phase | Status | Team | Completion |
|-------|--------|------|------------|
| Phase 1: Foundation | 🟡 In Progress | Alpha | 25% |
| Phase 2: Observation | ⚪ Planned | Beta | 0% |
| Phase 3: Intelligence | ⚪ Planned | Gamma | 0% |
| Phase 4: Extension | ⚪ Planned | All | 0% |

**Current Sprint:** 1.2 (Voice Authentication)
**Next Milestone:** Complete Phase 1 (8 sprints)

---

## 11. Contributing

This is a personal project, but the multi-agent architecture is documented for educational purposes.

**Agent Contributions:**
* Dev agents: Follow specs in `tasks/`
* Argus: Security reviews in `audits/`
* Vesta: Test reports in `qc/`

---

## 12. License

Private project. Not licensed for external use.

---

## 13. Contact

**Owner:** Col
**Project Docs:** `README.md`, `CLAUDE.md`, `audits/SYSTEM_AUDIT_Dependencies_MultiAgent.md`
**Issue Tracking:** `tasks/` directory + `project_state.json`

---

**ARCHER:** Your personal AI companion. Built by AI, for humans.
