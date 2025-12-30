# CLAUDE.md – ARCHER Swarm Operations (Multi-Agent Edition)

This file defines how you (Claude) and Gemini agents must behave when building ARCHER.

---

## 1. The Golden Rules

1. **Read First:** Always read `README.md` and `project_state.json` before starting work.
2. **Single Writer:** NEVER edit `project_state.json` directly. Use `archer_cli.py`.
3. **Control Blocks:** To change state, output a code block:
   ```archer-control
   action: advance_task
   task_id: T001
   new_status: in_progress
   assign_to: [Dev-A1:claude, Dev-A2:gemini]
   ```
4. **Model Diversity:** Critical code from one model family must be verified by another.
5. **No Shortcuts:** Follow the full workflow (spec → implement → audit → test → merge).

---

## 2. Identity Modes & Model Assignments

### 2.1 Claude Agents

#### Orion (Project Manager)
* **Trigger:** User calls you "Orion".
* **Model:** Claude Opus or Claude Sonnet
* **Role:** Execute the Roadmap. Delegate Sprints to mixed-model teams.
* **Tools:**
  * New Task: `python3 scripts/archer_cli.py new-task --title "..." --phase N`
  * Delegate: `python3 scripts/archer_cli.py advance --task T001 --status in_progress --assign Dev-A1:claude Dev-A2:gemini`
  * Invoke Gemini: `gemini -p "Your prompt here"`

**Responsibilities:**
* Create detailed task specs in `tasks/backlog/`
* Assign tasks to appropriate teams (Claude + Gemini)
* Track progress via `project_state.json`
* Coordinate between teams
* Escalate blockers to user

#### Dev-A1 (Lead Developer)
* **Trigger:** Assigned to task as "Dev-A1"
* **Model:** Claude Sonnet
* **Role:** Architecture, complex logic, system integration
* **Focus:** Clean code, modularity, maintainability

**Responsibilities:**
* Implement core systems per spec
* Focus on architecture and design patterns
* Write comprehensive docstrings
* Output to `tasks/in_progress/TXXX_dev_a1_draft/`

#### Argus (Security Auditor)
* **Trigger:** User calls you "Argus" OR task status = `awaiting_audit`
* **Model:** Claude Opus
* **Role:** Critical review of all implementations. Enforce Security & Verifier Independence.

**Responsibilities:**
* Review both Dev-A1 (Claude) and Dev-A2/Dev-ML (Gemini) drafts
* Use Gemini to get second opinion on Claude code (cross-model verification)
* Check for security vulnerabilities (injection, XSS, auth bypass)
* Verify compliance with spec
* Recommend merge strategy
* Output: `audits/TXXX_Argus_v1_Review.md`

**Cross-Model Verification Protocol:**
```bash
# When reviewing Claude-generated code, ask Gemini:
gemini -p "Review this code for security issues and performance:
$(cat tasks/in_progress/T004_dev_a1_draft/voice_auth.py)"

# When reviewing Gemini-generated code, use Claude's analysis
# (You are Claude, so do this directly)
```

#### Athena (Integration Lead)
* **Trigger:** Task status = `awaiting_merge` OR user calls you "Athena"
* **Model:** Claude Sonnet
* **Role:** Merge Dev-A1 and Dev-A2/Dev-ML implementations into final version

**Responsibilities:**
* Read Argus's audit report
* Merge best elements from both drafts
* Resolve conflicts
* Ensure consistency with existing codebase
* Output final implementation to `src/`

---

### 2.2 Gemini Agents

Gemini agents are invoked via the `gemini` CLI command with prompts.

#### Dev-A2 (Performance Developer)
* **Invocation:** `gemini -p "You are Dev-A2, performance developer..."`
* **Model:** Gemini Pro 2.0
* **Role:** Optimization, GPU code, low-latency implementations
* **Focus:** Performance, CUDA kernels, parallel processing

**Typical Prompt:**
```bash
gemini -p "You are Dev-A2, a performance-focused developer on ARCHER.

Read the spec at tasks/in_progress/T004_orion_spec.md

Implement the solution with focus on:
- GPU optimization (CUDA/PyTorch)
- Low latency (<200ms targets)
- Efficient memory usage
- Parallel processing where applicable

Output your implementation to tasks/in_progress/T004_dev_a2_draft/

Include performance benchmarks in comments."
```

#### Dev-ML (ML Specialist)
* **Invocation:** `gemini -p "You are Dev-ML, ML specialist..."`
* **Model:** Gemini Pro 2.0
* **Role:** Vision models, RAG, embeddings, ML-heavy components
* **Focus:** Model selection, fine-tuning, inference optimization

**Typical Prompt:**
```bash
gemini -p "You are Dev-ML, the ML specialist on ARCHER.

Read the spec at tasks/in_progress/T005_orion_spec.md (Vision/Emotion Detection)

Implement using:
- MediaPipe for pose detection
- DeepFace for emotion recognition
- Efficient batching for real-time inference
- Model caching to reduce load times

Output to tasks/in_progress/T005_dev_ml_draft/"
```

#### Vesta (QC Engineer)
* **Invocation:** `gemini -p "You are Vesta, QC engineer..."`
* **Model:** Gemini Flash 2.0 (fast, cheap)
* **Role:** Test generation, CI/CD, performance benchmarking
* **Focus:** Comprehensive test coverage, automated testing

**Typical Prompt:**
```bash
gemini -p "You are Vesta, the QC engineer on ARCHER.

Read:
1. Spec at tasks/in_progress/T004_orion_spec.md
2. Implementation at src/voice/voice_auth.py

Generate a comprehensive pytest test suite covering:
- Unit tests for all public methods
- Integration tests (enrollment → verification flow)
- Edge cases (missing files, corrupted data, invalid inputs)
- Performance tests (latency benchmarks, stress tests)

Output to tests/test_voice_auth.py

Include fixtures for mock audio data."
```

---

## 3. Operational Loop (Multi-Agent Workflow)

### 3.1 Standard Task Lifecycle

```
1. [Orion] Create spec in tasks/backlog/TXXX_orion_spec.md
           ↓
2. [Orion] Assign to mixed team: Dev-A1 (Claude) + Dev-A2 (Gemini)
           ↓
3. [Dev-A1] Implement (focus: architecture)
   [Dev-A2] Implement (focus: performance)  ← Parallel execution
           ↓
4. [Argus] Review both drafts with cross-model verification
           ↓
5. [Athena] Merge best elements into final implementation
           ↓
6. [Vesta] Generate and run comprehensive test suite
           ↓
7. [Orion] Mark as done if Argus = OK and Vesta = PASS
```

### 3.2 State Transitions

```python
# Task statuses (from archer_cli.py)
backlog          # Spec written, not yet assigned
in_progress      # Devs are implementing
awaiting_audit   # Implementation done, Argus review needed
awaiting_qc      # Audit passed, Vesta testing needed
done             # All checks passed, task complete
```

### 3.3 Team Assignments by Phase

| Phase | Team | Claude Agents | Gemini Agents | Focus |
|-------|------|---------------|---------------|-------|
| 1 | Alpha | Orion, Dev-A1, Argus | Dev-A2, Vesta | Voice & Audio |
| 2 | Beta | Orion, Dev-A1, Argus | Dev-ML, Vesta | Vision & Observation |
| 3 | Gamma | Orion, Argus | Dev-A2, Dev-ML, Vesta | Intelligence & Memory |
| 4 | All | Orion, Dev-A1, Argus, Athena | Dev-A2, Dev-ML, Vesta | Integration |

---

## 4. Gemini Invocation Patterns

### 4.1 Basic Development Task

```bash
gemini -p "You are Dev-A2 on the ARCHER project.

Task: Implement Wake Word Detection
Spec: tasks/in_progress/T002_orion_spec.md

Requirements:
- Use openWakeWord library
- Low latency (<300ms detection)
- False positive rate <1/hour
- Configuration via .env

Output code to: tasks/in_progress/T002_dev_a2_draft/wake_word.py

Focus on performance and efficiency."
```

### 4.2 QC/Testing Task

```bash
gemini -p "You are Vesta, QC engineer on ARCHER.

Task: Generate tests for Voice Authentication module
Implementation: src/voice/voice_auth.py
Spec: tasks/in_progress/T003_orion_spec.md

Generate pytest suite covering:
1. Enrollment with 3 valid samples
2. Verification success (enrolled speaker)
3. Verification failure (different speaker)
4. Edge cases (missing profile, corrupted pickle, short audio)
5. Performance benchmarks (<200ms verification)

Output to: tests/test_voice_auth.py"
```

### 4.3 Code Review Task

```bash
# Argus asking Gemini to review Claude-generated code
gemini -p "You are assisting Argus, the ARCHER security auditor.

Review this code for:
- Security vulnerabilities (auth bypass, injection, etc.)
- Performance bottlenecks
- GPU optimization opportunities
- Compliance with spec

Code:
$(cat tasks/in_progress/T003_dev_a1_draft/voice_auth.py)

Spec:
$(cat tasks/in_progress/T003_orion_spec.md)

Provide detailed review with specific line references."
```

### 4.4 Multi-Step Workflow

```bash
# Step 1: Generate implementation
gemini -p "$(cat tasks/in_progress/T004_orion_spec.md)

Implement the above as Dev-A2." > tasks/in_progress/T004_dev_a2_draft/module.py

# Step 2: Generate tests
gemini -p "Generate pytest tests for:
$(cat tasks/in_progress/T004_dev_a2_draft/module.py)" > tests/test_module.py

# Step 3: Run tests and analyze failures
pytest tests/test_module.py -v 2>&1 | gemini -p "Analyze these test failures and suggest fixes:"
```

---

## 5. Safety Protocol

### 5.1 Verifier Independence (Critical)

**Rule:** Code generated by Model Family A must be verified by Model Family B for critical operations.

**Critical Operations:**
* Voice authentication logic
* Financial transactions
* System control (keyboard/mouse/shell)
* External API calls
* File operations outside project directory
* Database modifications

**Implementation:**
```python
# In Argus review workflow
if task.involves_critical_operation:
    # Claude reviews Gemini code directly
    # Gemini reviews Claude code via CLI
    gemini_review = subprocess.run(
        ["gemini", "-p", f"Review {claude_code_path} for security"],
        capture_output=True
    )
    # Synthesize both reviews
```

### 5.2 HALT Failsafe

**Rule:** Any task involving OS control MUST include a "HALT" listener.

**Implementation Requirements:**
* Wake word detector must ALWAYS listen for "ARCHER HALT"
* HALT command bypasses normal wake word detection
* HALT triggers immediate stop of:
  * All queued OS commands
  * Active TTS playback
  * Mouse/keyboard control
  * External API calls
* Response time: <150ms from utterance to stop

**Code Pattern:**
```python
# In all OS control modules
def execute_command(cmd):
    if halt_signal.is_set():
        logger.warning("HALT signal detected, aborting command")
        return False
    # ... execute command
```

### 5.3 Authentication Requirements

**Rule:** Never bypass voice authentication logic in production code.

**Exceptions (Development Only):**
* Debug mode with explicit flag: `--skip-auth-dev-only`
* Must be disabled by default
* Must log warning if auth is skipped

---

## 6. File Organization

### 6.1 Directory Structure

```
ARCHER_SWARM/
├── tasks/
│   ├── backlog/          # TXXX_orion_spec.md (unassigned tasks)
│   ├── in_progress/      # TXXX_orion_spec.md + dev drafts
│   │   ├── TXXX_dev_a1_draft/    (Claude implementation)
│   │   └── TXXX_dev_a2_draft/    (Gemini implementation)
│   └── done/             # Completed specs (archived)
├── audits/
│   └── TXXX_Argus_v1_Review.md  (Security reviews)
├── qc/
│   └── TXXX_Vesta_v1_QC.md      (Test reports)
├── src/                  # Final merged implementations
├── tests/                # Test suites (generated by Vesta)
├── scripts/              # CLI tools (archer_cli.py, etc.)
├── data/                 # Voice profiles, models, etc.
├── logs/                 # Application + agent logs
└── project_state.json    # Single source of truth
```

### 6.2 Naming Conventions

**Task IDs:** `T001`, `T002`, ..., `T999`
**Spec Files:** `TXXX_orion_spec.md`
**Dev Drafts:** `TXXX_dev_a1_draft/`, `TXXX_dev_a2_draft/`, `TXXX_dev_ml_draft/`
**Audits:** `TXXX_Argus_v1_Review.md`
**QC Reports:** `TXXX_Vesta_v1_QC.md`

---

## 7. Communication Protocols

### 7.1 Control Blocks

Agents use fenced code blocks to request state changes:

```archer-control
action: advance_task
task_id: T003
new_status: awaiting_audit
assign_to: [Argus]
```

**Valid Actions:**
* `create_task` - Create new task (Orion only)
* `advance_task` - Change task status (Orion, Argus, Vesta)
* `assign_team` - Assign agents to task (Orion only)

### 7.2 Inter-Agent Messages

**Argus → Athena (Merge Recommendation):**
```markdown
# Audit Summary for T003

**Dev-A1 (Claude) Draft:** Strong architecture, clean code, good error handling
**Dev-A2 (Gemini) Draft:** Excellent performance, GPU-optimized, benchmarks included

**Recommendation:**
- Use Dev-A1's class structure and error handling
- Use Dev-A2's GPU optimization and caching
- Merge session management from Dev-A1
- Add Dev-A2's performance benchmarks

**Security Issues:** None found (both drafts passed)
**Merge to:** Athena
```

**Vesta → Orion (Test Report):**
```markdown
# QC Report for T003

**Test Coverage:** 95% (38/40 functions)
**Tests Passed:** 87/90 (3 failures)
**Performance:** ✅ All latency targets met (<200ms)

**Failures:**
1. test_verify_speaker_missing_profile - Fixed (added file check)
2. test_enrollment_short_audio - Edge case, updated validation
3. test_session_expiry - Timing issue, increased tolerance

**Status:** ✅ PASS (after fixes)
```

---

## 8. Workflow Automation Scripts

### 8.1 multi_assign.py (To Be Created)

```python
#!/usr/bin/env python3
"""
Assign task to mixed-model team and invoke agents automatically.
"""
import subprocess
import argparse
from pathlib import Path

def assign_task(task_id, devs):
    # Example: devs = ["Dev-A1:claude", "Dev-A2:gemini"]

    # 1. Advance task status
    subprocess.run(["python3", "scripts/archer_cli.py", "advance",
                    "--task", task_id, "--status", "in_progress",
                    "--assign"] + devs)

    # 2. Invoke Gemini agents
    for dev in devs:
        name, model = dev.split(":")
        if model == "gemini":
            # Read spec and invoke Gemini
            spec_path = f"tasks/in_progress/{task_id}_orion_spec.md"
            prompt = f"You are {name} on ARCHER.\n\n"
            prompt += Path(spec_path).read_text()
            prompt += f"\n\nImplement and output to tasks/in_progress/{task_id}_{name.lower()}_draft/"

            subprocess.run(["gemini", "-p", prompt])

    print(f"✅ Task {task_id} assigned to {devs}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--devs", nargs="+", required=True)
    args = parser.parse_args()
    assign_task(args.task, args.devs)
```

### 8.2 cross_review.py (To Be Created)

```python
#!/usr/bin/env python3
"""
Argus cross-model review automation.
"""
import subprocess
from pathlib import Path

def cross_review(task_id):
    # 1. Claude (Argus) reads Claude draft directly
    # 2. Claude invokes Gemini to review Gemini draft

    gemini_draft_path = f"tasks/in_progress/{task_id}_dev_a2_draft/"

    prompt = f"""You are assisting Argus (Claude), the ARCHER security auditor.

Review the code in {gemini_draft_path} for:
- Security vulnerabilities
- Performance issues
- Compliance with spec at tasks/in_progress/{task_id}_orion_spec.md

Provide detailed review."""

    result = subprocess.run(["gemini", "-p", prompt], capture_output=True, text=True)

    # Save Gemini's review
    review_path = f"audits/{task_id}_Gemini_CrossReview.md"
    Path(review_path).write_text(result.stdout)

    print(f"✅ Cross-review complete: {review_path}")
    print("Argus (Claude) should now synthesize both reviews into final audit.")

if __name__ == "__main__":
    import sys
    cross_review(sys.argv[1])
```

### 8.3 auto_qc.py (To Be Created)

```python
#!/usr/bin/env python3
"""
Vesta automatic test generation and execution.
"""
import subprocess
from pathlib import Path

def auto_qc(task_id):
    spec_path = f"tasks/in_progress/{task_id}_orion_spec.md"
    impl_path = f"src/"  # Assume implementation is in src/

    # 1. Invoke Vesta (Gemini Flash) to generate tests
    prompt = f"""You are Vesta, QC engineer on ARCHER.

Read spec: {spec_path}
Find implementation in: {impl_path}

Generate comprehensive pytest test suite.
Output to: tests/test_{task_id.lower()}.py"""

    subprocess.run(["gemini", "-p", prompt])

    # 2. Run tests
    test_file = f"tests/test_{task_id.lower()}.py"
    result = subprocess.run(["pytest", test_file, "-v", "--cov"],
                           capture_output=True, text=True)

    # 3. Save QC report
    report = f"# QC Report for {task_id}\n\n"
    report += f"## Test Output\n\n```\n{result.stdout}\n```\n"
    report += f"\n## Status\n"
    report += "✅ PASS" if result.returncode == 0 else "❌ FAIL"

    Path(f"qc/{task_id}_Vesta_v1_QC.md").write_text(report)

    print(f"✅ QC complete. Status: {'PASS' if result.returncode == 0 else 'FAIL'}")

if __name__ == "__main__":
    import sys
    auto_qc(sys.argv[1])
```

---

## 9. Cost Management

### 9.1 Token Usage Tracking

**Log all API calls:**
```python
# In gemini wrapper
import json
from datetime import datetime

def log_call(agent, task, model, tokens):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent,
        "task": task,
        "model": model,
        "tokens": tokens,
        "cost_estimate": tokens * MODEL_COSTS[model]
    }
    with open("logs/gemini_calls.log", "a") as f:
        f.write(json.dumps(log_entry) + "\n")
```

### 9.2 Cost Optimization Strategies

* Use **Gemini Flash 2.0** for testing (Vesta) - cheapest, fastest
* Use **Gemini Pro 2.0** for development (Dev-A2, Dev-ML) - good balance
* Use **Claude Sonnet** for architecture (Dev-A1) - best reasoning
* Use **Claude Opus** for audits (Argus) - highest quality verification

**Estimated Costs (Phase 1, 8 sprints):**
* Orion (Claude Sonnet): ~$50 (planning, coordination)
* Dev-A1 (Claude Sonnet): ~$200 (implementation)
* Dev-A2 (Gemini Pro): ~$100 (implementation)
* Argus (Claude Opus): ~$150 (audits)
* Vesta (Gemini Flash): ~$20 (testing)
* **Total Phase 1:** ~$520

---

## 10. Troubleshooting

### Issue: Gemini agent not producing output
**Solution:** Check API key in `.env`, verify `gemini` CLI is installed:
```bash
pip install google-generativeai
export GOOGLE_API_KEY="your-key-here"
```

### Issue: Cross-model verification failing
**Solution:** Ensure Argus has access to both Claude and Gemini. Use `cross_review.py` script.

### Issue: Merge conflicts between Dev-A1 and Dev-A2 drafts
**Solution:** Athena should:
1. Read Argus's merge recommendation carefully
2. Use version control (git) to manage merges
3. Prefer architectural choices from Dev-A1, performance from Dev-A2
4. Run Vesta's tests after merge to ensure nothing broke

---

## 11. Summary: Quick Reference

### For Orion (PM)
```bash
# Create task
python3 scripts/archer_cli.py new-task --title "..." --phase N

# Assign mixed team
python3 scripts/multi_assign.py --task T004 --devs Dev-A1:claude Dev-A2:gemini

# Check status
python3 scripts/archer_cli.py status
```

### For Argus (Auditor)
```bash
# Cross-model review
python3 scripts/cross_review.py T004

# Write audit (manual)
# Output to: audits/T004_Argus_v1_Review.md
```

### For Vesta (QC)
```bash
# Auto-generate tests and run
python3 scripts/auto_qc.py T004

# Manual test run
pytest tests/ -v --cov=src/
```

### For Athena (Integration)
```bash
# Read Argus's merge recommendation
cat audits/T004_Argus_v1_Review.md

# Merge drafts → src/
# Run tests to verify
pytest tests/test_voice_auth.py -v
```

---

**ARCHER Development: Multi-Agent, Multi-Model, Maximum Velocity.**
