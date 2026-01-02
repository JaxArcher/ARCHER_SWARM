# ARCHER Backend - LLM Integration & Agent Personalities Module 02

## 🚀 ARCHER Backend (NEW - LLM Integration)

### Quick Start

**Start the backend:**
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8002
```

**Test with curl:**
```bash
# Basic conversation
curl -X POST http://localhost:8002/agent/invoke \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "What is the capital of France?"}]}'

# PC control intent
curl -X POST http://localhost:8002/agent/invoke \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Open YouTube"}]}'
```

### Configuration

Edit `.env` file for LLM settings:
```bash
# Ollama (GPU) - Primary
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3:8b

# LM Studio (CPU) - Fallback
LMSTUDIO_URL=http://localhost:1234/v1
LMSTUDIO_MODEL=llama-3.2-1b-instruct
```

### Key Features

- ✅ **Ollama (GPU) primary** - Fast conversation responses
- ✅ **LM Studio (CPU) fallback** - Automatic fallback when Ollama unavailable
- ✅ **PC control intent detection** - Open URLs, launch apps, control volume
- ✅ **GUI compatible** - Returns `{final_response, control_plan}` format
- ✅ **Health monitoring** - `/health` endpoint for status checks

### Endpoints

**POST /agent/invoke** - Main conversation endpoint
**GET /health** - Health check endpoint
**GET /** - Root status endpoint

### Testing

```bash
# Run demo
python3 demo_backend.py

# Run integration tests
python3 test_integration.py
python3 test_agent_invoke.py
```

## 🎯 Agent Personalities Module 02

### Overview

This module implements 5 distinct agent personalities for the ARCHER SWARM system as specified in the development plan (Sheet 4 & Sheet 6).
=======

## Components

### 1. Agent Personalities (5 Agents)

**Location:** `backend/agents/`

- **Trainer Agent** (`trainer_agent.py`)
  - Personality: Direct, no-nonsense, tough love
  - Concerns: nutrition, exercise, posture, physical_health, sleep_physical
  - Example: "Four days of red meat. Non-negotiable: tomorrow is chicken."

- **Therapist Agent** (`therapist_agent.py`)
  - Personality: Warm, understanding, non-judgmental
  - Concerns: stress, anxiety, isolation, mental_health, relationships
  - Example: "I'm noticing you've been pretty isolated. Want to talk about it?"

- **Assistant Agent** (`assistant_agent.py`)
  - Personality: Practical, solutions-focused
  - Concerns: productivity, deadlines, organization, scheduling
  - Example: "Proposal due tomorrow, you're organizing your desk. Classic avoidance."

- **Finance Agent** (`finance_agent.py`)
  - Personality: Data-driven, straightforward
  - Concerns: budgeting, spending, saving, debt, financial_planning
  - Example: "Your spending is 15% over budget this month. Let's look at specific categories."

- **Investment Agent** (`investment_agent.py`)
  - Personality: Sharp, data-driven, probabilistic thinker
  - Concerns: market_movements, portfolio, learning, risk
  - Example: "Market is up 1.2% today with tech leading. Given your risk profile, consider rebalancing."

### 2. Personality Engine

**Location:** `backend/personality_engine.py`

- Routes concerns to appropriate agents based on personality profiles
- Maintains PERSONALITIES dictionary with tone, priority, and communication style
- Provides personality consistency verification (0-1 scale)
- Supports adaptation based on user feedback

### 3. Conversation Manager

**Location:** `backend/conversation_manager.py`

- Handles multi-turn conversations with personality consistency
- Methods:
  - `start_conversation()` - Begin thread with initial message
  - `continue_conversation()` - Maintain context and personality
  - `end_conversation()` - Log outcome
  - `handle_multi_agent_scenarios()` - Complex coordination scenarios

## Multi-Agent Scenarios

1. **Finance + Therapist Coordination**
   - Finance agent analyzes spending patterns
   - Therapist explores emotional reasons behind spending
   - Combined recommendation addresses both financial and emotional aspects

2. **Trainer + Therapist Coordination**
   - Trainer notices workout avoidance
   - Therapist explores fatigue/stress underlying causes
   - Combined approach addresses physical discipline and mental well-being

## Testing

Run the test suite to verify all components:

```bash
python3 test_agent_personalities.py
```

The test covers:
- Individual agent personality responses
- Personality routing accuracy
- Conversation management flow
- Multi-agent scenario coordination
- Personality consistency scoring

## Integration Notes

- All agents are ready to integrate with Module 01's concern structure
- Agents use a simple MockLLM for testing - replace with actual LLM endpoint
- Investment agent has additional market analysis capabilities (yfinance integration)
- Personality engine automatically routes concerns to appropriate agents

## Implementation Status

✅ All 5 agent personalities implemented
✅ PersonalityEngine with routing and consistency checking
✅ ConversationManager with multi-turn conversation support
✅ Multi-agent coordination scenarios
✅ Comprehensive testing suite
✅ Ready for integration with Module 01