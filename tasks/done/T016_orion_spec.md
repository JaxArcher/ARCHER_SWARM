# T016: Phase 2: Observation & Proactive Agents Integration

## Phase 2 | Integration Sprint

## Overview
Integrate the Observer Agent with passive vision analytics and connect all Phase 2 agents (Therapist, Trainer) to the shared memory system. This task brings ARCHER's "eyes" and proactive personality to life, enabling continuous monitoring and natural, context-aware interactions.

## Technical Requirements

### 1. Observer Agent Full Integration
**Location:** `src/vision/observer.py` (extend existing)

**Requirements:**
* Continuous background monitoring of webcam (1 FPS, privacy-compliant).
* Real-time pose/emotion detection using MediaPipe/DeepFace.
* Event publishing to bus: `USER_PRESENT`, `EMOTION_DETECTED`, `POSTURE_CHANGE`.
* Integration with semantic memory for profile building.

### 2. Therapist Agent Implementation
**Location:** `src/agents/therapist.py`

**Core Responsibilities:**
* Access shared vector memory for user profile (habits, emotions).
* Proactive check-ins based on observation data (e.g., "You seem stressed today, want to talk?").
* Natural conversation flow, adapting tone to user's mood.
* Schedule routine wellness prompts (configurable times).

**Personality Engine:**
* Evolving EI: Learn from interactions, adjust empathy level.
* Memory integration: Recall past conversations for continuity.

### 3. Trainer Agent Implementation
**Location:** `src/agents/trainer.py`

**Features:**
* Vision-based nutrition logging (analyze webcam for food items).
* Exercise prompting: Micro-workouts, posture corrections.
* Intervention logic: Alert if habits deviate from goals.
* Integration with Observer for real-time feedback.

### 4. Memory System Expansion
**Requirements:**
* Extend semantic memory schema for user profiles.
* Implement episodic logging for observations/conversations.
* Vector embeddings for cross-agent context sharing.

### 5. Event Bus Enhancements
**Location:** `src/events/bus.py`

**New Events:**
* `vision.user_emotion` - Emotion detection results
* `therapist.checkin_triggered` - Proactive wellness prompt
* `trainer.exercise_reminder` - Fitness intervention

### 6. GUI Integration (Optional)
* Orb reactions to user presence/emotion.
* Status indicators for active monitoring.

## Deliverables
1. `src/vision/observer.py` - Full observer implementation
2. `src/agents/therapist.py` - Proactive therapist agent
3. `src/agents/trainer.py` - Health/fitness agent
4. `src/memory/semantic_profile.json` - Extended schema
5. Tests for all components
6. Updated `.env` with vision/agent configs

## Success Criteria
1. Observer detects user presence/emotion accurately (>80%).
2. Therapist initiates natural check-ins based on mood.
3. Trainer provides timely exercise/nutrition prompts.
4. All agents share context via memory.
5. Privacy: No raw video storage, only derived metadata.

## Dependencies
* MediaPipe, DeepFace, ChromaDB
* Existing voice pipeline for integration

## Out of Scope
* Stock Expert (Phase 3)
* R&D Agent (Phase 3)
* Remote access (Phase 4)

---

```archer-control
action: advance_task
task_id: T016
status: dev_in_progress
assign_to: [Dev-A1, Dev-A2]
```