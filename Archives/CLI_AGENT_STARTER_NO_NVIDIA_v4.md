# ARCHER SWARM 2.0 - CLI AGENT STARTER INSTRUCTIONS (NVIDIA-FREE)

**Project:** ARCHER (Advanced Responsive Computing Helper & Executive Resource)  
**Architecture:** Docker/WSL Microservices with CPU/GPU Optimization  
**Development Model:** Modular with Multiple CLI Agents Working in Parallel

---

## 🎯 YOUR MISSION

You are a CLI development agent building ARCHER SWARM 2.0 - a JARVIS-like AI personal assistant with proactive intelligence that acts like a concerned friend.

---

## 📋 QUICK START (3 STEPS)

### **STEP 1: Read Your Assignment**

Open: **ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx**

Navigate to the sheet for your assigned module:
- **Agent-Proactive** → Sheet 3: "Module 01 Instructions"
- **Agent-Personalities** → Sheet 4: "Module 02 Instructions"
- **Agent-Builder** → Sheet 5: "Builder Agent Instructions"
- **Agent-Investment** → Sheet 6: "Module 02 Complete Code" (Investment Agent section)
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
1. **ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx** - Your detailed instructions
2. **NVIDIA_FREE_TECH_STACK.md** - Complete accessible tech stack guide
3. **ARCHER_MASTER_COORDINATION.md** - Communication protocols & templates
4. **ARCHER_COMPLETE_SUMMARY.md** - Quick project overview

### **Refer As Needed:**
- Sheet 1 (Excel): All 125 features for context
- Sheet 2 (Excel): Module dependencies
- ARCHER_MASTER_COORDINATION.md: Coding standards, testing checklist

---

## 🗂️ PROJECT STRUCTURE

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
│   │   └── investment_agent.py   # NEW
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

## 🔧 CURRENT TECH STACK (100% ACCESSIBLE - NO NVIDIA API)

### **LLMs (via Ollama or LM Studio):**
- **Conversational:** Llama 3.1 8B or Qwen2.5 7B
- **Coding:** Qwen2.5-Coder-7B
- **Reasoning:** DeepSeek-R1-Distill-8B
- **Mental Health:** Llama 3.1 8B (specialized prompt)
- **Deployment:** Ollama (http://localhost:11434) or LM Studio (http://localhost:1234)

### **Vision:**
- **Observer (CPU):** Qwen2-VL-7B or Llama 3.2 Vision 11B (~10-12GB RAM, 10-15 sec per analysis)
- **Real-time (GPU):** Llama 3.2 Vision 11B (swap on demand for "what do you see" queries)
- **Lightweight:** CLIP (sentence-transformers/clip-vit-base-patch32) for basic scene classification

### **TTS/STT:**
- **TTS:** Chatterbox or F5-TTS (Docker containers - already working)
- **STT:** Faster Whisper (local GPU or CPU)

### **Image Generation:**
- **FLUX-schnell** or **SD-Turbo** (swap on demand, ~8-12GB VRAM)

### **Embeddings:**
- **all-MiniLM-L6-v2** (sentence-transformers, 80MB, CPU-friendly)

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
2. **Observer Vision:** CPU-based (Qwen2-VL or Llama 3.2 Vision), document for future container migration
3. **Specialized Models:** Separate tools in `backend/tools/model_tools/`
4. **File Naming:** No duplicates (launcher.py, api_server.py, etc.)
5. **TTS:** Docker containers (working, needs reconfiguration)
6. **Agent Personalities:** Distinct system prompts for Trainer/Therapist/Assistant/Finance/Investment
7. **NO NVIDIA API:** All models accessible via Ollama, LM Studio, or HuggingFace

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
- Module 10: Investment Agent (integrates with Module 02)

---

## 🔍 COMMUNICATION PROTOCOL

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

1. **NO NVIDIA API** - Use Ollama/LM Studio/HuggingFace only
2. **Observer Vision on CPU** - Qwen2-VL-7B or Llama 3.2 Vision (10-15 sec acceptable)
3. **File Naming:** Check corrected structure (launcher.py, api_server.py)
4. **TTS Working:** Chatterbox/F5-TTS in Docker, just needs reconfiguration
5. **Document Optimizations:** Tag temporary solutions with "⚠️ PERFORMANCE OPTIMIZATION NEEDED"
6. **Communicate Early:** Don't work in silence, post updates frequently
7. **Test Thoroughly:** No module is complete without tests
8. **Refer to NVIDIA_FREE_TECH_STACK.md** for complete model installation instructions

---

## Running CLI Agents (Local Execution)

### Environment Loading Order

ARCHER loads environment variables from `.env` **at process start**, before
any CLI arguments are parsed or agent logic is executed.

This guarantees:
- `ARCHER_ROOT` is available for path resolution
- API keys (if present) are loaded consistently
- No hardcoded paths are required

### Example Command

```bash
python scripts/agent_runner.py \
  --agent FINANCE_MARKETS \
  --task tasks/T001_market_brief.md

Notes:
.env must exist in the ARCHER repository root
.env is never committed
If ARCHER_ROOT is not set, the system falls back to repo-relative inference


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
- ✅ 100% accessible tech stack (NO NVIDIA API needed)
- ✅ Complete model installation guide

**Your Excel sheet has everything you need. Follow it phase-by-phase.**

**Questions? Check NVIDIA_FREE_TECH_STACK.md or ARCHER_MASTER_COORDINATION.md or ask in AGENT_COMMUNICATION.md**

**Let's build the AI that actually cares! 🚀**

---

## 📖 QUICK REFERENCE

| Need | Look Here |
|------|-----------|
| My detailed instructions | Excel Sheet 3, 4, or 5 (your module) |
| All features for context | Excel Sheet 1 |
| Module dependencies | Excel Sheet 2 |
| Drop-in code for agents | Excel Sheet 6 |
| Tech stack details | NVIDIA_FREE_TECH_STACK.md |
| Model installation | NVIDIA_FREE_TECH_STACK.md |
| File templates | ARCHER_MASTER_COORDINATION.md |
| Communication protocols | ARCHER_MASTER_COORDINATION.md |
| Coding standards | ARCHER_MASTER_COORDINATION.md |
| Testing checklist | ARCHER_MASTER_COORDINATION.md |
| Project overview | ARCHER_COMPLETE_SUMMARY.md |
| Current status | MODULE_STATUS.md (you'll create) |
| Inter-agent messages | AGENT_COMMUNICATION.md (you'll create) |

---

## 🔧 INSTALLATION QUICK START

```bash
# Install Ollama (primary LLM server)
curl -fsSL https://ollama.ai/install.sh | sh

# Pull all models
ollama pull llama3.1:8b              # Conversational
ollama pull llama3.2-vision:11b      # Vision (optional, GPU)
ollama pull qwen2.5-coder:7b         # Coding
ollama pull deepseek-r1:8b           # Reasoning

# Install Python dependencies
pip install transformers torch pillow              # Vision (CPU)
pip install faster-whisper                         # STT
pip install sentence-transformers chromadb        # Embeddings
pip install mem0ai                                # Memory
pip install yfinance pandas                       # Investment Agent
pip install langchain langchain-openai            # LLM integration
pip install PyQt6 opencv-python                   # GUI

# TTS already configured in Docker
docker-compose up -d chatterbox-tts
```

**Everything accessible. No NVIDIA API required! ✅**
