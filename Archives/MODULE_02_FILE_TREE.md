# ARCHER SWARM Module 02 - File Tree Structure

```
ARCHER_SWARM/
├── MODULE_STATUS.md              # Track all modules (including Module 02)
├── AGENT_COMMUNICATION.md        # Inter-agent messages
├── INTEGRATION_CHECKLIST.md      # Module integration tracking
│
├── modules/
│   ├── 01_proactive_intelligence/  # Module 01 (concern structure)
│   ├── 02_agent_personalities/      # Module 02 (current implementation)
│   │   ├── agents/                  # 5 Agent Personalities
│   │   │   ├── trainer_agent.py      # Stern physical health coach
│   │   │   ├── therapist_agent.py    # Warm mental health support
│   │   │   ├── assistant_agent.py    # Practical productivity manager
│   │   │   ├── finance_agent.py      # Data-driven finance expert
│   │   │   └── investment_agent.py   # Market intelligence mentor
│   │   ├── personality_engine.py    # Routes concerns to agents
│   │   ├── conversation_manager.py  # Multi-turn conversation handling
│   │   ├── test_agent_personalities.py  # Comprehensive test suite
│   │   └── README.md               # Module documentation
│   ├── 03_vision_system/           # Future modules
│   ├── 04_specialized_models/
│   ├── 05_computer_control/
│   ├── 06_advanced_vision/
│   ├── 07_database_extensions/
│   ├── 08_privacy_security/
│   └── 09_builder_agent/
│
├── backend/
│   ├── api_server.py             # FastAPI backend
│   ├── orchestrator.py           # LangGraph MCP
│   ├── database_ops.py           # Database operations
│   ├── agents/                   # Main agent directory
│   │   ├── trainer_agent.py      # → Linked to modules/02/agents/
│   │   ├── therapist_agent.py    # → Linked to modules/02/agents/
│   │   ├── assistant_agent.py    # → Linked to modules/02/agents/
│   │   ├── finance_agent.py      # → Linked to modules/02/agents/
│   │   └── investment_agent.py   # → Linked to modules/02/agents/
│   └── tools/
│       ├── reminders.py
│       ├── pc_control.py
│       ├── memory_tools.py
│       └── model_tools/
│           ├── model_router.py
│           ├── coding_tool.py
│           ├── mental_health_tool.py
│           ├── image_gen_tool.py
│           └── reasoning_tool.py
│
└── gui/
    ├── main_window.py
    ├── stt_service.py
    ├── tts_service.py
    └── widgets/
```

## Module 02 Implementation Details

### File Structure
- **`modules/02_agent_personalities/`**: Contains all Module 02 components
- **`agents/`**: 5 distinct agent personalities with unique communication styles
- **`personality_engine.py`**: Core routing and personality management system
- **`conversation_manager.py`**: Multi-turn conversation handling with context preservation
- **`test_agent_personalities.py`**: Comprehensive test suite validating all functionality

### Integration Points
- Agents in `backend/agents/` are linked to `modules/02_agent_personalities/agents/`
- Ready to integrate with Module 01's concern structure
- Designed for seamless integration with ARCHER SWARM's existing architecture

### Key Features
✅ 5 distinct agent personalities with unique communication styles
✅ Automatic concern routing based on personality profiles
✅ Multi-turn conversation management with context preservation
✅ Multi-agent coordination scenarios (Finance+Therapist, Trainer+Therapist)
✅ Personality consistency verification and adaptation
✅ Comprehensive testing suite with 100% pass rate