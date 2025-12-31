# ARCHER SWARM 2.0
**Advanced Responsive Computing Helper & Executive Resource**

> A JARVIS-like AI personal assistant with proactive intelligence that acts like a concerned friend who genuinely cares about your wellbeing.

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-required-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-Private-red.svg)]()

---

## 🎯 Overview

ARCHER is an ambitious AI personal assistant system designed for comprehensive local processing with strong privacy principles. It combines voice control, computer vision, memory integration, PC automation, and most importantly - **proactive intelligence** that monitors your behavior patterns and intervenes like a concerned friend would.

**Key Features:**
- 🧠 **Proactive Intelligence** - Notices behavioral patterns and intervenes naturally
- 🎭 **Agent Personalities** - Distinct voices (Trainer/Therapist/Assistant/Finance/Investment)
- 👁️ **Ambient Vision** - CPU-based behavioral monitoring for privacy
- 🎤 **Voice Control** - Wake word detection, STT/TTS, natural conversation
- 💾 **Persistent Memory** - Mem0 integration for long-term context
- 🖥️ **Computer Control** - PC automation with safety features
- 🔒 **Privacy First** - All processing local, no cloud dependencies, **NO NVIDIA API required**

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ARCHER SWARM 2.0                         │
│                                                             │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Voice I/O  │  │ Vision System │  │  PC Control  │      │
│  │  (STT/TTS)   │  │  (Observer)   │  │  (Safety)    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                  │              │
│         └─────────────────┼──────────────────┘              │
│                           ↓                                 │
│              ┌────────────────────────┐                     │
│              │   Orchestrator (MCP)   │                     │
│              │    LangGraph Router    │                     │
│              └────────┬───────────────┘                     │
│                       │                                     │
│         ┌─────────────┼─────────────┐                       │
│         ↓             ↓             ↓                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │ Trainer  │  │Therapist │  │Assistant │  │Investment│  │
│  │ (Stern)  │  │ (Caring) │  │(Helpful) │  │ (Sharp)  │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
│         ↑             ↑             ↑             ↑        │
│         └─────────────┼─────────────┴─────────────┘        │
│                       ↓                                     │
│         ┌─────────────────────────────┐                     │
│         │ Proactive Intelligence      │                     │
│         │ - Pattern Recognition       │                     │
│         │ - Behavior Analysis         │                     │
│         │ - Interruption Intelligence │                     │
│         └─────────────────────────────┘                     │
│                       ↓                                     │
│         ┌─────────────────────────────┐                     │
│         │     Memory System (Mem0)    │                     │
│         │  ChromaDB + SQLite          │                     │
│         └─────────────────────────────┘                     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11-3.13
- Docker & Docker Compose
- 16GB+ RAM (32GB+ recommended)
- NVIDIA GPU (RTX 3060+ recommended, 16GB VRAM ideal)
- Windows 10/11 with WSL2
- **NO NVIDIA NGC API access required** - all models via Ollama/HuggingFace

### Environment Setup
Create a `.env` file (DO NOT COMMIT):
ARCHER_ROOT=D:\ARCHER_SWARM

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/ARCHER_SWARM.git
cd ARCHER_SWARM

# Install Ollama (primary LLM server)
curl -fsSL https://ollama.ai/install.sh | sh

# Pull models
ollama pull llama3.1:8b              # Conversational
ollama pull llama3.2-vision:11b      # Vision
ollama pull qwen2.5-coder:7b         # Coding
ollama pull deepseek-r1:8b           # Reasoning

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements-core.txt
pip install -r requirements-gui.txt

# Set up Docker services (TTS)
docker-compose up -d

# Launch ARCHER
python launcher.py
```

---

## 📁 Project Structure

```
ARCHER_SWARM/
├── docs/                                    # Documentation
│   ├── ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx
│   ├── NVIDIA_FREE_TECH_STACK.md
│   ├── CLI_AGENT_STARTER.md
│   ├── ARCHER_MASTER_COORDINATION.md
│   └── ARCHER_COMPLETE_SUMMARY.md
│
├── modules/                                 # Modular components
│   ├── 01_proactive_intelligence/
│   ├── 02_agent_personalities/
│   ├── 03_vision_system/
│   ├── 04_specialized_models/
│   ├── 05_computer_control/
│   ├── 06_advanced_vision/
│   ├── 07_database_extensions/
│   ├── 08_privacy_security/
│   └── 09_builder_agent/
│
├── backend/                                 # Core backend
│   ├── api_server.py                       # FastAPI application
│   ├── orchestrator.py                     # LangGraph MCP
│   ├── database_ops.py                     # Database operations
│   ├── agents/                             # Agent implementations
│   │   ├── trainer_agent.py
│   │   ├── therapist_agent.py
│   │   ├── assistant_agent.py
│   │   ├── finance_agent.py
│   │   └── investment_agent.py
│   └── tools/                              # Agent tools
│       ├── reminders.py
│       ├── pc_control.py
│       ├── memory_tools.py
│       └── model_tools/                    # Specialized model tools
│           ├── model_router.py
│           ├── coding_tool.py
│           ├── mental_health_tool.py
│           ├── image_gen_tool.py
│           └── reasoning_tool.py
│
├── gui/                                     # PyQt6 GUI
│   ├── main_window.py
│   ├── stt_service.py
│   ├── tts_service.py
│   └── widgets/
│
├── launcher.py                              # Main entry point
├── voice_launcher.py                        # Voice wake word detection
├── observer_daemon.py                       # Ambient monitoring
├── state_manager.py                         # Central state coordination
├── memory_integration.py                    # Mem0 interface
├── docker-compose.yml                       # Container orchestration
├── requirements-core.txt                    # Core dependencies
├── requirements-gui.txt                     # GUI dependencies
└── README.md                                # This file
```

---

## 🎭 Agent Personalities

ARCHER features 5 distinct agent personalities for natural, context-appropriate interactions:

### 🏋️ **Trainer Agent** (Stern Coach)
- **Personality:** Direct, no-nonsense, tough love
- **Focus:** Physical health, nutrition, exercise, posture
- **Example:** *"Four days of red meat. Non-negotiable: tomorrow is chicken."*

### 🧘 **Therapist Agent** (Caring Friend)
- **Personality:** Warm, understanding, non-judgmental
- **Focus:** Mental health, stress, emotional wellbeing
- **Example:** *"I'm noticing you've been isolated. Want to talk about it?"*

### 📋 **Assistant Agent** (Helpful Organizer)
- **Personality:** Practical, solutions-focused, slightly pushy
- **Focus:** Productivity, tasks, deadlines, organization
- **Example:** *"Proposal due tomorrow, you're organizing your desk. Classic avoidance."*

### 💰 **Finance Agent** (Pragmatic Advisor)
- **Personality:** Data-driven, straightforward about money
- **Focus:** Spending, budgeting, daily financial health
- **Example:** *"Third delivery this week - $75 spent, $100 left in budget."*

### 📈 **Investment Agent** (Market Intelligence Mentor)
- **Personality:** Sharp, data-driven, probabilistic thinker
- **Focus:** Market monitoring, investment education, actionable advice
- **Example:** *"Rates repriced after CPI; that's why growth sold off. Given your horizon, I'd dollar-cost average into quality, but avoid highly levered cyclicals until spreads stabilize."*

---

## 🧠 Proactive Intelligence

ARCHER's proactive system monitors behavioral patterns and intervenes like a concerned friend:

### Pattern Recognition
- **Dietary Patterns:** Red meat 4+ days, missing meals, no vegetables
- **Sleep Patterns:** Sleep deprivation, irregular schedule
- **Activity Patterns:** Extended sitting, poor posture, no exercise
- **Social Patterns:** Isolation, withdrawal from activities

### Behavior Analysis
Uses LLM-based "concerned friend" analysis to identify patterns that warrant intervention:
- Health & wellness concerns
- Goal alignment conflicts
- Breaking successful habits
- Contradictions between actions and words
- Mental health indicators

### Interruption Intelligence
Decides when and how to interrupt naturally:
- ✅ Interrupts during: Idle time, browsing, natural break points
- ❌ Doesn't interrupt during: Meetings, phone calls, flow state (unless urgent)
- 🎯 Learns from reactions: Adjusts sensitivity based on user feedback

---

## 🔧 Technology Stack (100% Accessible - NO NVIDIA API)

### Voice & Audio
- **TTS:** Chatterbox or F5-TTS (Docker containers)
- **STT:** Faster Whisper (local GPU)
- **Wake Word:** Porcupine or openWakeWord

### Language Models (via Ollama/LM Studio)
- **Conversational:** Llama 3.1 8B or Qwen2.5 7B
- **Coding:** Qwen2.5-Coder-7B
- **Reasoning:** DeepSeek-R1-Distill-8B
- **Mental Health:** Llama 3.1 8B (specialized prompt)
- **Deployment:** Ollama (http://localhost:11434) or LM Studio (http://localhost:1234)

### Vision
- **Observer (CPU):** Qwen2-VL-7B or Llama 3.2 Vision 11B (~10-12GB RAM, 10-15 sec) Vision-based observation runs asynchronously and may lag real time by 10–15 seconds when CPU-based.
- **Real-time (GPU):** Llama 3.2 Vision 11B (on-demand)
- **Lightweight:** CLIP (for basic scene classification)

### Image Generation
- **Primary:** FLUX-schnell (~8-12GB VRAM)
- **Backup:** SD-Turbo

### Memory & Data
- **Memory:** Mem0 (hybrid system)
- **Vector DB:** ChromaDB
- **Structured DB:** SQLite
- **Embeddings:** all-MiniLM-L6-v2 (80MB, sentence-transformers)

### Framework
- **Backend:** FastAPI
- **Orchestration:** LangGraph
- **GUI:** PyQt6
- **Containers:** Docker + Docker Compose

---

## 💻 Development

### For Contributors

See `docs/CLI_AGENT_STARTER_NO_NVIDIA_v4.md` for getting started with development.

### Module Development

Each module is self-contained with:
- `README.md` - Module overview
- `STATUS.md` - Development progress
- `tests/` - Unit and integration tests
- `docs/` - API documentation

### Communication Protocol

Developers communicate via:
- `MODULE_STATUS.md` - Overall project status
- `AGENT_COMMUNICATION.md` - Inter-module messages
- `INTEGRATION_CHECKLIST.md` - Integration tracking

### Testing

```bash
# Run module tests
cd modules/01_proactive_intelligence
pytest tests/ -v

# Run integration tests
cd integration
pytest integration_tests/ -v

# Run full test suite
pytest . -v --cov
```

---

## 🔒 Privacy & Security

ARCHER prioritizes privacy and security:

### Privacy Features
- ✅ **Local Processing:** All AI processing on local hardware
- ✅ **No Cloud Dependencies:** No data sent to cloud services (NO NVIDIA API)
- ✅ **Privacy Modes:** Pause observation, incognito conversations
- ✅ **Data Controls:** Selective memory retention, time-based deletion

### Security Features
- 🔐 **Encryption:** AES-256 for databases, TLS for communications
- 📝 **Audit Logs:** Immutable trail of all actions
- 🛡️ **Emergency HALT:** Kill switch for all operations
- ✅ **Confirmation System:** User approval for destructive operations

---

## 📊 Current Status

**Version:** 2.0 (In Development)  
**Architecture:** Microservices with Docker/WSL  
**Tech Stack:** 100% Accessible (NO NVIDIA API)

### Module Status

| Module | Status | Progress |
|--------|--------|----------|
| 01 - Proactive Intelligence | 🟡 In Progress | 60% |
| 02 - Agent Personalities | ⚪ Planned | 0% |
| 03 - Vision System | ⚪ Planned | 0% |
| 04 - Specialized Models | 🟡 Research | 10% |
| 05 - Computer Control | ⚪ Planned | 0% |
| 06 - Advanced Vision | ⚪ Planned | 0% |
| 07 - Database Extensions | ⚪ Planned | 0% |
| 08 - Privacy & Security | ⚪ Planned | 0% |
| 09 - Builder Agent | ⚪ Planned | 0% |
| 10 - Investment Agent | ⚪ Planned | 0% |

### Completed Features (v1.0)
- ✅ Voice wake word detection
- ✅ Basic STT/TTS integration
- ✅ PyQt6 GUI with webcam
- ✅ Mem0 memory system
- ✅ Basic computer control
- ✅ Observer daemon structure

### In Progress (v2.0)
- 🟡 Proactive intelligence system
- 🟡 Agent personality differentiation
- 🟡 CPU-based vision monitoring
- 🟡 Specialized model integration

---

## 🛣️ Roadmap

### Phase 1: Foundation (Week 1)
- ✅ Proactive intelligence system
- ✅ Database extensions
- ✅ Basic pattern detection

### Phase 2: Personalities (Week 2)
- ⚪ Agent personality implementation
- ⚪ Multi-turn conversations
- ⚪ Vision system integration

### Phase 3: Advanced Features (Week 3)
- ⚪ Specialized models
- ⚪ Computer control enhancements
- ⚪ Advanced vision features

### Phase 4: Polish (Week 4)
- ⚪ Privacy & security hardening
- ⚪ Performance optimization
- ⚪ Documentation completion

---

## 📖 Documentation

- **Development Plan:** `docs/ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx`
- **Tech Stack Guide:** `docs/NVIDIA_FREE_TECH_STACK.md`
- **Quick Start:** `docs/CLI_AGENT_STARTER_NO_NVIDIA_v4.md`
- **Coordination:** `docs/ARCHER_MASTER_COORDINATION.md`
- **Summary:** `docs/ARCHER_COMPLETE_SUMMARY.md`

---

## 🤝 Contributing

This is currently a private project. For collaborators:

1. Read `docs/CLI_AGENT_STARTER_NO_NVIDIA_v4.md`
2. Review assigned module in Excel documentation
3. Refer to `docs/NVIDIA_FREE_TECH_STACK.md` for model installation
4. Follow development protocols in `docs/ARCHER_MASTER_COORDINATION.md`
5. Communicate via `AGENT_COMMUNICATION.md`

---

## 📜 License

Private - All Rights Reserved

---

## 🙏 Acknowledgments

- **LangChain/LangGraph** - Agent orchestration framework
- **Mem0** - Hybrid memory system
- **Faster Whisper** - Local STT
- **Ollama/LM Studio** - Local LLM deployment
- **PyQt6** - GUI framework
- **MediaPipe** - Pose estimation
- **Meta AI** - Llama models
- **Alibaba Cloud** - Qwen models
- **Black Forest Labs** - FLUX image generation

---

## 📧 Contact

For questions or collaboration inquiries, please contact the project maintainer.

---

**ARCHER SWARM 2.0** - *The AI that actually cares* 🚀  
**100% Local, 100% Accessible, 0% Cloud APIs** ✅

