# ARCHER SWARM 2.0 - MASTER COORDINATION DOCUMENT (NVIDIA-FREE)
**Quick Reference Guide for All Agents**

---

## ⚠️ CRITICAL: TECH STACK REFERENCE

**Before starting ANY module, read:**
📖 **NVIDIA_FREE_TECH_STACK.md** - Complete accessible model guide

This document contains:
- ✅ All model replacements (Llama, Qwen, etc. - NOT Nemotron)
- ✅ Complete installation instructions
- ✅ Python code examples for every component
- ✅ VRAM management strategy
- ✅ Model swapping code

**NO NVIDIA NGC API access required. Everything via Ollama/HuggingFace.**

---

## 🎯 QUICK START FOR AGENTS

### **Your First Steps:**

1. **Read NVIDIA_FREE_TECH_STACK.md** to understand available models
2. **Read your specific instructions** in Excel (ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx)
3. **Create your module directory** structure
4. **Update MODULE_STATUS.md** with your status
5. **Read dependencies** - what do you need from other agents?
6. **Start development** following step-by-step guide
7. **Communicate progress** via AGENT_COMMUNICATION.md

---

## 📂 FILE STRUCTURE TEMPLATE

When you start your module, create this structure:

```bash
modules/[YOUR_MODULE]/
├── README.md                 # Module overview
├── STATUS.md                 # Your progress tracking
├── AGENT_INSTRUCTIONS.md     # Detailed steps (from Part 2)
├── requirements.txt          # Python dependencies
├── [main_component].py       # Your main code
├── [helper_component].py     # Supporting code
├── tests/
│   ├── test_main.py
│   ├── test_integration.py
│   └── README.md
└── docs/
    └── API.md                # API documentation
```

---

## 📝 TEMPLATE: README.md

```markdown
# Module [NUMBER]: [MODULE NAME]

## Overview
[Brief description of what this module does]

## Status
See STATUS.md for current progress

## Components
- **[Component 1]**: [Description]
- **[Component 2]**: [Description]

## Dependencies
- Module [X]: [What you need from it]
- External: [Any external dependencies]

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```python
from [module] import [Component]

# Example usage
component = Component()
result = component.do_something()
```

## Testing
```bash
pytest tests/ -v
```

## Integration Points
- **Inputs**: [What data/signals this module receives]
- **Outputs**: [What this module provides to others]

## API Documentation
See docs/API.md

## Known Issues
- [List any current issues]

## Future Enhancements
- [List planned improvements]
```

---

## 📝 TEMPLATE: STATUS.md

```markdown
# Module [NUMBER] - [NAME] Status

**Agent:** [Your Agent Name]  
**Started:** [Date]  
**Target Completion:** [Date]  
**Current Status:** [Not Started / In Progress / Testing / Complete]

---

## Progress Tracker

### Phase 1: [Phase Name]
- [ ] Task 1
- [ ] Task 2  
- [ ] Task 3

**Status:** [Not Started / In Progress / Complete]  
**ETA:** [Date]

### Phase 2: [Phase Name]
- [ ] Task 1
- [ ] Task 2

**Status:** [Not Started / In Progress / Complete]  
**ETA:** [Date]

---

## Daily Updates

### [Date] - Morning
**Working On:** [Current task]  
**Progress:** [Percentage or description]  
**Blockers:** [None / Description]

### [Date] - Evening
**Completed:** [What got done]  
**Next:** [Tomorrow's plan]  
**Notes:** [Any important notes]

---

## Completed Milestones
✅ [Date] - [Milestone description]  
✅ [Date] - [Milestone description]

## Current Blockers
⚠️ [Description of blocker]  
➡️ Waiting on: [Agent/Module]

## Help Needed
❓ [What help you need and from whom]
```

---

## 📝 TEMPLATE: AGENT_COMMUNICATION.md Entry

```markdown
## [TIMESTAMP] - [YOUR_AGENT_NAME]

**Module:** [Module number and name]  
**Status:** [Started / In Progress / Blocked / Complete / Handoff]

**Update:**
[Description of what you did]

**Deliverables:**
- [File path]: [Description]
- [File path]: [Description]

**Messages:**
- @[Other-Agent]: [Message for them]
- @[Other-Agent]: [Another message]

**Blockers:**
[None / Description of what's blocking you]

**Next Steps:**
[What you're doing next]

---
```

---

## 🔄 COMMUNICATION PROTOCOLS

### **When to Update MODULE_STATUS.md:**
- ✅ Start of each work session
- ✅ After completing major task
- ✅ End of each work session
- ✅ When status changes (blocked, complete, etc.)

### **When to Update AGENT_COMMUNICATION.md:**
- ✅ When you need something from another agent
- ✅ When you complete a deliverable for another agent
- ✅ When you have a blocker
- ✅ When you finish a major milestone

### **When to Create Integration Request:**
- ✅ When your module needs to interface with another
- ✅ Document the required API/interface
- ✅ Tag the relevant agent with @[Agent-Name]

---

## 🧪 TESTING CHECKLIST

Before marking your module complete:

### **Unit Tests**
- [ ] All components have unit tests
- [ ] Tests cover happy path
- [ ] Tests cover error cases
- [ ] Tests cover edge cases
- [ ] All tests passing

### **Integration Tests**
- [ ] Integration with dependency modules tested
- [ ] Data flow verified
- [ ] Error handling tested
- [ ] Performance acceptable

### **Documentation**
- [ ] README.md complete
- [ ] API.md complete
- [ ] Code comments present
- [ ] Examples provided

### **Code Quality**
- [ ] Code follows project style
- [ ] No hardcoded values (use config)
- [ ] Error messages clear
- [ ] Logging implemented

---

## 📊 MODULE DEPENDENCIES QUICK REFERENCE

```
Module 01 (Proactive Intelligence)
├─ Needs: Observer data, Memory access
└─ Provides: Concern objects, Pattern detection

Module 02 (Agent Personalities)
├─ Needs: Concerns from Module 01
└─ Provides: Natural language interventions

Module 03 (Vision)
├─ Needs: Camera access, Observer integration
└─ Provides: Behavioral data to Module 01

Module 04 (Specialized Models)
├─ Needs: Model research, GPU management
└─ Provides: Specialized AI capabilities

Module 05 (Computer Control)
├─ Needs: Security checks from Module 08
└─ Provides: PC automation capabilities

Module 06 (Advanced Vision)
├─ Needs: Basic vision from Module 03
└─ Provides: Enhanced visual understanding

Module 07 (Database)
├─ Needs: Schema from Module 01
└─ Provides: Data persistence layer

Module 08 (Security)
├─ Needs: Understanding of all modules
└─ Provides: Privacy and security layer
```

---

## 🎯 PRIORITY QUICK REFERENCE

### **Start Immediately (P0):**
- Module 01 (Proactive Intelligence)
- Module 07 (Database Extensions)

### **Start in Parallel (P0/P1):**
- Module 04 (Model Research - can be done independently)
- Module 08 (Security - planning phase)

### **Start After Module 01 (P1):**
- Module 02 (Agent Personalities)
- Module 03 (Vision System)

### **Start After Prerequisites (P1):**
- Module 05 (Computer Control - needs Module 08)
- Module 06 (Advanced Vision - needs Module 03)

---

## 🚨 CRITICAL REMINDERS

### **Performance Documentation:**
Every time you make a temporary decision for speed (like putting Observer vision in main process), DOCUMENT IT:

```python
# ⚠️ PERFORMANCE OPTIMIZATION NEEDED
# Current: Running in main process for rapid development
# Future: Should be in dedicated container
# Expected Impact: 20% latency reduction
# Effort: 2-3 days
# Priority: High (post-MVP)
```

### **Security Considerations:**
If your module handles:
- User data → Consult Module 08 (Security)
- PC control → Requires confirmation system
- Network access → Needs encryption

### **Testing is Non-Negotiable:**
- No module is "complete" without tests
- Integration tests are MANDATORY
- Performance tests for critical paths

### **Communication is Key:**
- Don't work in silence
- Ask questions early
- Report blockers immediately
- Celebrate wins publicly

---

## 📖 CODING STANDARDS

**Reference Documents:**
- **NVIDIA_FREE_TECH_STACK.md** - Model installation and usage
- **ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx** - Your module instructions

### **Python Style:**
```python
# Use type hints
def detect_pattern(data: Dict, threshold: float = 0.8) -> List[Pattern]:
    """
    Detect patterns in user behavior data.
    
    Args:
        data: Dictionary containing behavioral data
        threshold: Detection sensitivity (0-1)
        
    Returns:
        List of detected Pattern objects
        
    Raises:
        ValueError: If data format is invalid
    """
    pass

# Use docstrings for all public functions
# Use descriptive variable names
# Keep functions focused and small
# Handle errors gracefully
```

### **Configuration:**
```python
# Don't hardcode values
BAD:  if sitting_hours > 4:
GOOD: if sitting_hours > config.SITTING_THRESHOLD:

# Use environment variables for sensitive data
import os
API_KEY = os.getenv('ARCHER_API_KEY')

# Use config files for tunable parameters
from config import CAPTURE_INTERVAL, ANALYSIS_THRESHOLD
```

### **Logging:**
```python
import logging

logger = logging.getLogger(__name__)

# Use appropriate log levels
logger.debug("Detailed diagnostic info")
logger.info("Normal operation milestones")
logger.warning("Something unusual but handled")
logger.error("Error occurred but recoverable")
logger.critical("System-breaking error")
```

---

## 🔧 TROUBLESHOOTING GUIDE

### **"I'm blocked waiting for another module"**
1. Update STATUS.md with blocker
2. Post in AGENT_COMMUNICATION.md tagging the agent
3. Work on tests or documentation while waiting
4. Consider creating mock/stub for the dependency

### **"My tests are failing"**
1. Check if dependencies are installed
2. Verify test data is correct
3. Check for environment-specific issues
4. Ask for help in AGENT_COMMUNICATION.md

### **"I don't understand the requirements"**
1. Read the relevant section in Part 1 (Features)
2. Read your module details in Part 2 (Instructions)
3. Check similar modules for examples
4. Ask clarifying questions in AGENT_COMMUNICATION.md

### **"Performance is worse than expected"**
1. Document current performance in STATUS.md
2. Note as optimization candidate
3. Continue development (don't optimize prematurely)
4. Address in optimization phase

---

## 🎉 COMPLETION CHECKLIST

Before marking your module complete:

### **Code Complete:**
- [ ] All components implemented
- [ ] All unit tests passing
- [ ] Integration tests passing
- [ ] Performance acceptable
- [ ] No critical bugs

### **Documentation Complete:**
- [ ] README.md finished
- [ ] API documentation complete
- [ ] Code well-commented
- [ ] Examples provided

### **Integration Ready:**
- [ ] Interface/API stable
- [ ] Dependencies documented
- [ ] Integration points tested
- [ ] Other agents notified

### **Quality Verified:**
- [ ] Code reviewed (self or peer)
- [ ] No hardcoded values
- [ ] Error handling robust
- [ ] Logging comprehensive

### **Handoff Prepared:**
- [ ] Handoff document created
- [ ] Known issues documented
- [ ] Future enhancements listed
- [ ] Next agent notified

---

## 📞 GET HELP

### **Ask Questions:**
Post in AGENT_COMMUNICATION.md:
```markdown
## [TIMESTAMP] - [YOUR_AGENT] - QUESTION

**Module:** [Your module]  
**Question for:** @[Target-Agent] or @ALL

**Question:**
[Your question]

**Context:**
[Why you're asking, what you've tried]
```

### **Report Blocker:**
```markdown
## [TIMESTAMP] - [YOUR_AGENT] - BLOCKER

**Module:** [Your module]  
**Blocked on:** [What's blocking you]  
**Impact:** [High / Medium / Low]  
**Waiting for:** @[Agent] to [what they need to do]

**Workaround:**
[What you're doing in the meantime]
```

### **Request Review:**
```markdown
## [TIMESTAMP] - [YOUR_AGENT] - REVIEW REQUEST

**Module:** [Your module]  
**Reviewer:** @[Agent] (optional, or @ALL)

**Review Needed For:**
- [File path]: [What to review]

**Focus Areas:**
[What you want feedback on]
```

---

## 🚀 LET'S BUILD!

Remember:
- 🎯 Focus on your module's objectives
- 🤝 Communicate early and often
- 🧪 Test thoroughly
- 📝 Document everything
- 🎉 Celebrate progress
- 🔄 Iterate and improve

**ARCHER SWARM 2.0 - We're building a concerned friend AI that actually cares! Let's make it happen! 🚀**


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

