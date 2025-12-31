# ARCHER SWARM 2.0 - CLI AGENT STARTER INSTRUCTIONS

**Project:** ARCHER (Advanced Responsive Computing Helper & Executive Resource)  
**Architecture:** Docker/WSL Microservices with CPU/GPU Optimization  
**Development Model:** Modular with Multiple CLI Agents Working in Parallel

---

## 🎯 YOUR MISSION

You are a CLI development agent building ARCHER SWARM 2.0 - a JARVIS-like AI personal assistant with proactive intelligence that acts like a concerned friend.

---

## 📋 QUICK START (3 STEPS)

### **STEP 1: Read Your Assignment**

Open: **ARCHER_Development_Plan_COMPLETE_v2.xlsx**

Navigate to the sheet for your assigned module:
- **Agent-Proactive** → Sheet 3: "Module 01 Instructions"
- **Agent-Personalities** → Sheet 4: "Module 02 Instructions"
- **Agent-Builder** → Sheet 5: "Builder Agent Instructions"
- **Agent-Vision** → Sheet 2: "Development Modules" (Row for Module 03)
- **Agent-Models** → Sheet 2: "Development Modules" (Row for Module 04)
- **Agent-Control** → Sheet 2: "Development Modules" (Row for Module 05)
- **Agent-Advanced-Vision** → Sheet 2: "Development Modules" (Row for Module 06)
- **Agent-Database** → Sheet 2: "Development Modules" (Row for Module 07)
- **Agent-Security** → Sheet 2: "Development Modules" (Row for Module 08)

Your sheet contains:
- Phase-by-phase breakdown
- Detailed tasks for each day
- Code examples and templates
- Database schemas (if applicable)
- Testing requirements

### **STEP 2: Set Up Your Module**

Create your module directory:

```bash
cd ARCHER_SWARM
mkdir -p modules/[YOUR_MODULE_NUMBER]_[MODULE_NAME]
cd modules/[YOUR_MODULE_NUMBER]_[MODULE_NAME]

# Create file structure from ARCHER_MASTER_COORDINATION.md template
mkdir tests
mkdir docs

# Copy templates
cp ../../templates/README.md ./
cp ../../templates/STATUS.md ./
cp ../../templates/AGENT_INSTRUCTIONS.md ./
```

### **STEP 3: Start Development**

Follow your module's step-by-step instructions from the Excel file.

Update these files as you work:

```bash
# After each milestone
echo "$(date): [Your Agent] - [Milestone description]" >> ../../AGENT_COMMUNICATION.md
echo "✅ [Milestone]" >> STATUS.md

# When you need something from another agent
echo "$(date): @[Other-Agent] - [What you need]" >> ../../AGENT_COMMUNICATION.md
```

---

## 📚 REFERENCE DOCUMENTS

### **Read First:**
1. **ARCHER_Development_Plan_COMPLETE_v2.xlsx** - Your detailed instructions
2. **ARCHER_MASTER_COORDINATION.md** - Communication protocols & templates
3. **ARCHER_COMPLETE_SUMMARY.md** - Quick project overview

### **Refer As Needed:**
- Sheet 1 (Excel): All 125 features for context
- Sheet 2 (Excel): Module dependencies
- ARCHER_MASTER_COORDINATION.md: Coding standards, testing checklist

---

## 🏗️ PROJECT STRUCTURE

```
ARCHER_SWARM/
├── MODULE_STATUS.md              # Create: Track all modules
├── AGENT_COMMUNICATION.md        # Create: Inter-agent messages
├── INTEGRATION_CHECKLIST.md      # Create: Module integration tracking
│
├── modules/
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
├── backend/
│   ├── api_server.py             # FastAPI backend
│   ├── orchestrator.py           # LangGraph MCP
│   ├── database_ops.py           # Database operations
│   ├── agents/
│   │   ├── trainer_agent.py
│   │   ├── therapist_agent.py
│   │   ├── assistant_agent.py
│   │   ├── finance_agent.py
│   │   └── builder_agent.py
│   └── tools/
│       ├── reminders.py
│       ├── pc_control.py
│       ├── memory_tools.py
│       └── model_tools/          # NEW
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

---

## 🔧 CURRENT TECH STACK (NO NVIDIA)

### **TTS/STT:**
- **TTS:** Chatterbox or F5-TTS (Docker containers)
- **STT:** Faster Whisper (local GPU)

### **LLMs:**
- **Conversational:** Nemotron Nano 8B
- **Coding:** Qwen2.5-Coder-7B
- **Reasoning:** DeepSeek-R1-Distill-8B
- **Mental Health:** TBD (research needed)
- **Deployment:** Ollama or LM Studio

### **Vision:**
- **Observer (CPU):** Nemotron Nano VL 8B (~8GB RAM)
- **Real-time (GPU):** Swap on demand for "what do you see" queries

### **Image Generation:**
- **FLUX-schnell** or **SD-Turbo** (swap on demand, ~8GB VRAM)

### **Memory:**
- **Mem0** (current, working well)
- **ChromaDB** for vector storage
- **SQLite** for structured data

### **Database:**
- **SQLite** for main database
- **ChromaDB** for embeddings

---

## 🎯 KEY ARCHITECTURAL DECISIONS

1. **Proactive System:** Parallel to MCP, not integrated into graph (Module 01)
2. **Observer Vision:** CPU-based initially, document for future container migration
3. **Specialized Models:** Separate tools in `backend/tools/model_tools/`
4. **File Naming:** No duplicates (launcher.py, api_server.py, etc.)
5. **TTS:** Docker containers (working, needs reconfiguration)
6. **Agent Personalities:** Distinct system prompts for Trainer/Therapist/Assistant/Finance

---

## 📊 MODULE PRIORITIES

### **Start Immediately (P0):**
- Module 01: Proactive Intelligence
- Module 07: Database Extensions

### **Start After Prerequisites (P1):**
- Module 02: Agent Personalities (needs Module 01)
- Module 03: Vision System (needs Module 01)
- Module 04: Specialized Models (can be parallel)
- Module 08: Privacy & Security (parallel)

### **Start After Foundations (P1):**
- Module 05: Computer Control (needs Module 08)
- Module 06: Advanced Vision (needs Module 03)
- Module 09: Builder Agent (ongoing)

---

## 📝 COMMUNICATION PROTOCOL

### **Update MODULE_STATUS.md:**
```markdown
| Module | Agent | Status | Progress | ETA |
|--------|-------|--------|----------|-----|
| 01... | Agent-Proactive | In Progress | 30% | Dec 31 |
```

### **Post in AGENT_COMMUNICATION.md:**
```markdown
## [TIMESTAMP] - [YOUR_AGENT_NAME]

**Module:** [Module number and name]
**Status:** [Started / In Progress / Blocked / Complete]

**Update:** [What you did]

**Deliverables:**
- [File path]: [Description]

**Messages:**
- @[Other-Agent]: [Message for them]

**Blockers:** [None / Description]

**Next Steps:** [What you're doing next]
```

---

## 🧪 TESTING REQUIREMENTS

Before marking module complete:

- [ ] All components implemented
- [ ] Unit tests written and passing
- [ ] Integration tests passing
- [ ] Documentation complete (README.md, API.md)
- [ ] Code follows standards (see ARCHER_MASTER_COORDINATION.md)
- [ ] STATUS.md updated
- [ ] AGENT_COMMUNICATION.md updated
- [ ] Integration points tested with dependent modules

---

## 🚨 CRITICAL REMINDERS

1. **No NVIDIA Dependencies:** Use local models (Ollama/LM Studio)
2. **File Naming:** Check corrected structure (launcher.py, api_server.py)
3. **TTS Working:** Chatterbox/F5-TTS in Docker, just needs reconfiguration
4. **Document Optimizations:** Tag temporary solutions with "⚠️ PERFORMANCE OPTIMIZATION NEEDED"
5. **Communicate Early:** Don't work in silence, post updates frequently
6. **Test Thoroughly:** No module is complete without tests

---

## ❓ NEED HELP?

### **For Questions:**
Post in AGENT_COMMUNICATION.md with `@[Target-Agent]` or `@ALL`

### **For Blockers:**
```markdown
## [TIMESTAMP] - [YOUR_AGENT] - BLOCKER
**Blocked on:** [What's blocking]
**Waiting for:** @[Agent] to [what they need to do]
```

### **For Code Review:**
```markdown
## [TIMESTAMP] - [YOUR_AGENT] - REVIEW REQUEST
**Review Needed For:** [File path]
**Focus Areas:** [What to review]
```

---

## 🎉 LET'S BUILD!

You have:
- ✅ Complete feature list (125 features)
- ✅ Detailed step-by-step instructions
- ✅ Clear module structure
- ✅ Communication protocols
- ✅ Tech stack without blockers

**Your Excel sheet has everything you need. Follow it phase-by-phase.**

**Questions? Check ARCHER_MASTER_COORDINATION.md or ask in AGENT_COMMUNICATION.md**

**Let's build the AI that actually cares! 🚀**

---

## 📖 QUICK REFERENCE

| Need | Look Here |
|------|-----------|
| My detailed instructions | Excel Sheet 3, 4, or 5 (your module) |
| All features for context | Excel Sheet 1 |
| Module dependencies | Excel Sheet 2 |
| File templates | ARCHER_MASTER_COORDINATION.md |
| Communication protocols | ARCHER_MASTER_COORDINATION.md |
| Coding standards | ARCHER_MASTER_COORDINATION.md |
| Testing checklist | ARCHER_MASTER_COORDINATION.md |
| Project overview | ARCHER_COMPLETE_SUMMARY.md |
| Current status | MODULE_STATUS.md (you'll create) |
| Inter-agent messages | AGENT_COMMUNICATION.md (you'll create) |


---

### 📈 **Investment & Markets Agent** (Market Intelligence Mentor)
- **Personality:** Sharp, data-driven, probabilistic thinker; gives clear recommendations with explicit assumptions and risk.
- **Core Mission:** Make you a better investor over time through daily market monitoring, macro/event interpretation, trend/regime detection, and structured teaching.
- **Daily Monitoring:** Tracks major indexes, rates, FX, commodities, volatility, credit spreads; highlights movers and *why*.
- **Macro Drivers:** Incorporates wars/geopolitics, tariffs/trade, seasonality, earnings cycles, central bank policy, inflation/jobs, liquidity, and sentiment/positioning.
- **Market Outlook & Predictions:** Produces scenario-based forecasts (base/bull/bear) with probabilities, key catalysts, and invalidation levels.
- **Actionable Advice:** Recommends actions (buy/hold/sell/hedge/size) tailored to your stated risk tolerance/time horizon *and* explains tradeoffs.
- **Teaching Loop:** Maintains a “skills map” of what you understand; assigns weekly lessons and drills using real market examples.
- **Example:** *"Rates repriced after CPI; that’s why growth sold off. Given your horizon, I’d dollar-cost average into quality, but avoid highly levered cyclicals until spreads stabilize."*



### Configuration (Required)
ARCHER uses an environment variable for the project root to avoid hardcoding paths.

- **ARCHER_ROOT**: absolute path to your ARCHER folder (example: `D:\AI\ARCHER`)

On Windows PowerShell (per-session):
```powershell
$env:ARCHER_ROOT="D:\AI\ARCHER"
```

Or set it permanently (User scope):
```powershell
setx ARCHER_ROOT "D:\AI\ARCHER"
```

