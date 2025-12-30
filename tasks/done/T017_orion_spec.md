# T017: Phase 3: Intelligence & Expert Agents

## Phase 3 | Intelligence Sprint

## Overview
Implement the expert agents (Stock Expert, R&D) and enhance the Assistant with advanced tools. This phase transforms ARCHER from a reactive assistant to a proactive expert system with self-improvement capabilities.

## Technical Requirements

### 1. Stock Expert Agent Implementation
**Location:** `src/agents/stock_expert.py`

**Core Responsibilities:**
* Real-time market monitoring via APIs (Alpha Vantage, Yahoo Finance).
* Portfolio tracking and alerts based on user-defined thresholds.
* Technical analysis and trading recommendations.
* Verifier integration for all financial actions.

**Features:**
* Market data fetching (stocks, crypto, indices).
* Portfolio analysis and risk assessment.
* Proactive alerts for price movements, news.
* 2FA verification for trades (simulated).

### 2. R&D Agent Implementation
**Location:** `src/agents/rnd_agent.py`

**Core Responsibilities:**
* Monitor AI innovations (ArXiv, HuggingFace, news aggregators).
* Local RAG index of AI papers and trends.
* Propose system improvements and model updates.
* Self-coding capabilities for minor enhancements.

**Features:**
* Scheduled scanning of AI sources.
* Vector indexing of research papers.
* Innovation detection and impact assessment.
* Sandboxed proposal generation.

### 3. Assistant Agent Enhancement
**Location:** `src/agents/assistant.py` (extend existing)

**New Tools:**
* Local file search and indexing.
* Reminder system with scheduling.
* Email/text drafting and monitoring.
* Web search and information retrieval.

**Integration:**
* Access to shared vector memory for context.
* Tool execution with verifier checks.

### 4. Verifier Independence Implementation
**Location:** `src/llm/verifier.py`

**Requirements:**
* Separate LLM model family for critical actions.
* Confidence scoring and hallucination detection.
* Multi-step verification pipeline.

### 5. Advanced Memory Features
**Requirements:**
* Episodic memory for conversation logs.
* Hierarchical memory management.
* Agentic memory networks for complex reasoning.

## Deliverables
1. `src/agents/stock_expert.py` - Financial advisor agent
2. `src/agents/rnd_agent.py` - Self-improvement agent
3. `src/agents/assistant.py` - Enhanced with tools
4. `src/llm/verifier.py` - Independent verification system
5. `src/memory/episodic_memory.py` - Conversation logging
6. Tests and API integrations

## Success Criteria
1. Stock Expert provides accurate market analysis and alerts.
2. R&D Agent identifies relevant AI innovations.
3. Assistant executes complex multi-tool tasks.
4. Verifier prevents unsafe actions.
5. Memory system supports advanced agent interactions.

## Dependencies
* Financial APIs (Alpha Vantage, etc.)
* News aggregators, ArXiv API
* Vector DB for RAG
* Additional LLM models for verification

## Out of Scope
* Remote access (Phase 4)
* Drone integration (Phase 4)
* Full smart home (Phase 4)

---

```archer-control
action: advance_task
task_id: T017
status: dev_in_progress
assign_to: [Dev-A1, Dev-A2]
```