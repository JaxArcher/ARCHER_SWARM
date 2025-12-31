# IN-PLACE REORGANIZATION INSTRUCTIONS FOR DEVELOPER AGENT

## MISSION
Reorganize the ARCHER project files at D:\ARCHER_SWARM into a proper modular structure, then update all import statements. Work directly in the existing project folder.

## CRITICAL SAFETY RULES

1. **BACKUP FIRST** - Before touching ANY files, create a complete backup:
   ```
   D:\ARCHER_SWARM  →  D:\ARCHER_SWARM_BACKUP_20251230
   ```

2. **Work in the original folder** - All reorganization happens in `D:\ARCHER_SWARM`

3. **Move files, don't copy** - Each file should exist in only ONE location after reorganization

4. **Preserve all files** - Do not delete anything during reorganization phase

5. **Test incrementally** - Verify structure after each phase before continuing

---

## TARGET DIRECTORY STRUCTURE

Create this structure inside `D:\ARCHER_SWARM\`:

```
D:\ARCHER_SWARM\
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── database_manager.py
│   │   ├── state_manager.py
│   │   ├── memory_integration.py
│   │   ├── events.py
│   │   ├── filter.py
│   │   ├── memory.py
│   │   ├── mcp/
│   │   │   ├── __init__.py
│   │   │   ├── master_graph.py
│   │   │   ├── graph.py
│   │   │   └── quality_gate.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── schemas.py
│   │   │   └── models.py
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── reminders.py
│   │   │   ├── memory_ops.py
│   │   │   ├── pc_control.py
│   │   │   ├── site_resolver.py
│   │   │   ├── test_kokoro.py
│   │   │   ├── kokoro_probe.py
│   │   │   └── diag_ort.py
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── observer_daemon.py
│   │   │   └── observer.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── launch_services_container.py
│   │   │   └── launch_services_with_mcp.py
│   │   └── rag/
│   │       └── __init__.py
│   └── config/
│       ├── __init__.py
│       └── skills.yaml
├── gui/
│   ├── __init__.py
│   ├── gui_main.py
│   ├── main_window.py
│   ├── canvas_widget.py
│   ├── console_widget.py
│   ├── orb_widget.py
│   ├── webcam_widget.py
│   ├── mic_observer.py
│   ├── stt_service.py
│   └── tts_service.py
├── scripts/
│   ├── launcher.py
│   ├── voice_launcher.py
│   ├── launch_archer.bat
│   ├── voice_launcher.bat
│   └── observer_daemon.bat
├── docs/
│   ├── ARCHER_Project_Roadmap_3SEP2025.docx
│   ├── ARCHER_Plan_with_mem0_2Sep2025.docx
│   ├── ARCHER_Development_Conversation_ChatGPT_Improvments.docx
│   ├── ARCHER_Script_and_File_Path_05SEP2025.xlsx
│   └── ARCHER_script_Voice_working_poorly_04nov2025.txt
├── docker-compose.yml
├── requirements-core.txt
├── requirements-gpu.txt
├── requirements-gui.txt
├── requirements-gui_lock.txt
├── .env
├── .gitignore
└── README.md
```

---

## PHASE 1: CREATE BACKUP (MANDATORY)

**Execute these commands:**

```powershell
# Create backup
Copy-Item -Path "D:\ARCHER_SWARM" -Destination "D:\ARCHER_SWARM_BACKUP_20251230" -Recurse

# Verify backup exists
Test-Path "D:\ARCHER_SWARM_BACKUP_20251230"
# Should return: True
```

**STOP if backup fails. Do not proceed without a successful backup.**

---

## PHASE 2: CREATE DIRECTORY STRUCTURE

**Working Directory:** `D:\ARCHER_SWARM`

**Execute:**

```powershell
cd D:\ARCHER_SWARM

# Create backend structure
New-Item -ItemType Directory -Path "backend\core\mcp" -Force
New-Item -ItemType Directory -Path "backend\core\models" -Force
New-Item -ItemType Directory -Path "backend\core\tools" -Force
New-Item -ItemType Directory -Path "backend\core\agents" -Force
New-Item -ItemType Directory -Path "backend\core\services" -Force
New-Item -ItemType Directory -Path "backend\core\rag" -Force
New-Item -ItemType Directory -Path "backend\config" -Force

# Create gui structure
New-Item -ItemType Directory -Path "gui" -Force

# Create scripts structure
New-Item -ItemType Directory -Path "scripts" -Force

# Create docs structure
New-Item -ItemType Directory -Path "docs" -Force

# Verify directories created
Get-ChildItem -Directory | Select-Object Name
```

**Expected output should show:** backend, gui, scripts, docs (plus any existing folders)

---

## PHASE 3: CREATE __init__.py FILES

**Execute:**

```powershell
cd D:\ARCHER_SWARM

# Backend package files
New-Item -ItemType File -Path "backend\__init__.py" -Force
New-Item -ItemType File -Path "backend\core\__init__.py" -Force
New-Item -ItemType File -Path "backend\core\mcp\__init__.py" -Force
New-Item -ItemType File -Path "backend\core\models\__init__.py" -Force
New-Item -ItemType File -Path "backend\core\agents\__init__.py" -Force
New-Item -ItemType File -Path "backend\core\services\__init__.py" -Force
New-Item -ItemType File -Path "backend\core\rag\__init__.py" -Force
New-Item -ItemType File -Path "backend\config\__init__.py" -Force

# GUI package file
New-Item -ItemType File -Path "gui\__init__.py" -Force

# Verify __init__.py files
Get-ChildItem -Recurse -Filter "__init__.py" | Select-Object FullName
```

---

## PHASE 4: MOVE FILES TO NEW STRUCTURE

**IMPORTANT:** Move files ONE AT A TIME and verify each move succeeds.

### 4.1: Move Backend Core Files

```powershell
cd D:\ARCHER_SWARM

# Move main backend files
Move-Item -Path "main.py" -Destination "backend\main.py" -Force
Move-Item -Path "requirements.txt" -Destination "backend\requirements.txt" -Force

# Move core files
Move-Item -Path "database_manager.py" -Destination "backend\core\database_manager.py" -Force
Move-Item -Path "state_manager.py" -Destination "backend\core\state_manager.py" -Force
Move-Item -Path "memory_integration.py" -Destination "backend\core\memory_integration.py" -Force
Move-Item -Path "events.py" -Destination "backend\core\events.py" -Force
Move-Item -Path "filter.py" -Destination "backend\core\filter.py" -Force
Move-Item -Path "memory.py" -Destination "backend\core\memory.py" -Force

# Verify
Get-ChildItem "backend\core\*.py" | Select-Object Name
```

### 4.2: Move MCP Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "master_graph.py" -Destination "backend\core\mcp\master_graph.py" -Force
Move-Item -Path "graph.py" -Destination "backend\core\mcp\graph.py" -Force
Move-Item -Path "quality_gate.py" -Destination "backend\core\mcp\quality_gate.py" -Force

# Verify
Get-ChildItem "backend\core\mcp\*.py" | Select-Object Name
```

### 4.3: Move Model Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "schemas.py" -Destination "backend\core\models\schemas.py" -Force
Move-Item -Path "models.py" -Destination "backend\core\models\models.py" -Force

# Verify
Get-ChildItem "backend\core\models\*.py" | Select-Object Name
```

### 4.4: Move Tool Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "reminders.py" -Destination "backend\core\tools\reminders.py" -Force
Move-Item -Path "memory_ops.py" -Destination "backend\core\tools\memory_ops.py" -Force
Move-Item -Path "pc_control.py" -Destination "backend\core\tools\pc_control.py" -Force
Move-Item -Path "site_resolver.py" -Destination "backend\core\tools\site_resolver.py" -Force
Move-Item -Path "test_kokoro.py" -Destination "backend\core\tools\test_kokoro.py" -Force
Move-Item -Path "kokoro_probe.py" -Destination "backend\core\tools\kokoro_probe.py" -Force
Move-Item -Path "diag_ort.py" -Destination "backend\core\tools\diag_ort.py" -Force

# Verify
Get-ChildItem "backend\core\tools\*.py" | Select-Object Name
```

### 4.5: Move Agent Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "observer_daemon.py" -Destination "backend\core\agents\observer_daemon.py" -Force
Move-Item -Path "observer.py" -Destination "backend\core\agents\observer.py" -Force

# Verify
Get-ChildItem "backend\core\agents\*.py" | Select-Object Name
```

### 4.6: Move Service Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "launch_services_container.py" -Destination "backend\core\services\launch_services_container.py" -Force
Move-Item -Path "launch_services_with_mcp.py" -Destination "backend\core\services\launch_services_with_mcp.py" -Force

# Verify
Get-ChildItem "backend\core\services\*.py" | Select-Object Name
```

### 4.7: Move Config Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "skills.yaml" -Destination "backend\config\skills.yaml" -Force

# Verify
Get-ChildItem "backend\config\*" | Select-Object Name
```

### 4.8: Move GUI Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "gui_main.py" -Destination "gui\gui_main.py" -Force
Move-Item -Path "main_window.py" -Destination "gui\main_window.py" -Force
Move-Item -Path "canvas_widget.py" -Destination "gui\canvas_widget.py" -Force
Move-Item -Path "console_widget.py" -Destination "gui\console_widget.py" -Force
Move-Item -Path "orb_widget.py" -Destination "gui\orb_widget.py" -Force
Move-Item -Path "webcam_widget.py" -Destination "gui\webcam_widget.py" -Force
Move-Item -Path "mic_observer.py" -Destination "gui\mic_observer.py" -Force
Move-Item -Path "stt_service.py" -Destination "gui\stt_service.py" -Force
Move-Item -Path "tts_service.py" -Destination "gui\tts_service.py" -Force

# Verify
Get-ChildItem "gui\*.py" | Select-Object Name
```

### 4.9: Move Script Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "launcher.py" -Destination "scripts\launcher.py" -Force
Move-Item -Path "voice_launcher.py" -Destination "scripts\voice_launcher.py" -Force
Move-Item -Path "launch_archer.bat" -Destination "scripts\launch_archer.bat" -Force
Move-Item -Path "voice_launcher.bat" -Destination "scripts\voice_launcher.bat" -Force
Move-Item -Path "observer_daemon.bat" -Destination "scripts\observer_daemon.bat" -Force

# Verify
Get-ChildItem "scripts\*" | Select-Object Name
```

### 4.10: Move Documentation Files

```powershell
cd D:\ARCHER_SWARM

Move-Item -Path "*.docx" -Destination "docs\" -Force
Move-Item -Path "*.xlsx" -Destination "docs\" -Force
Move-Item -Path "ARCHER_script_Voice_working_poorly_04nov2025.txt" -Destination "docs\" -Force

# Verify
Get-ChildItem "docs\*" | Select-Object Name
```

### 4.11: Organize Root Level Files

```powershell
cd D:\ARCHER_SWARM

# These stay at root (no move needed, just verify they exist):
# - docker-compose.yml
# - requirements-core.txt
# - requirements-gpu.txt
# - requirements-gui.txt
# - requirements-gui_lock.txt
# - .env (might be named _env)
# - .gitignore (might be named _gitignore)

# If env/gitignore have underscores, rename them:
if (Test-Path "_env") { Rename-Item "_env" ".env" }
if (Test-Path "_gitignore") { Rename-Item "_gitignore" ".gitignore" }

# Verify root files
Get-ChildItem -File | Select-Object Name
```

---

## PHASE 5: CREATE DOCKERFILE

**Create:** `D:\ARCHER_SWARM\backend\Dockerfile`

```dockerfile
# =============================================================================
# ARCHER Backend Dockerfile
# =============================================================================

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN useradd -m -u 10001 archer

WORKDIR /app

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .
RUN chown -R archer:archer /app

EXPOSE 8000

USER archer

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health', timeout=5)" || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## PHASE 6: CREATE tools/__init__.py WITH EXPORTS

**Create:** `D:\ARCHER_SWARM\backend\core\tools\__init__.py`

```python
"""
ARCHER Tools Package
Provides agent tools for the Master Control Program
"""

# Import all tools
try:
    from .reminders import set_reminder, get_reminders, complete_reminder
except ImportError as e:
    print(f"Warning: Could not import reminders: {e}")
    set_reminder = get_reminders = complete_reminder = None

try:
    from .memory_ops import save_observation, query_memories
except ImportError as e:
    print(f"Warning: Could not import memory_ops: {e}")
    save_observation = query_memories = None

try:
    from .pc_control import open_application, system_command
except ImportError as e:
    print(f"Warning: Could not import pc_control: {e}")
    open_application = system_command = None

try:
    from .site_resolver import resolve_site_or_search
except ImportError as e:
    print(f"Warning: Could not import site_resolver: {e}")
    resolve_site_or_search = None


def get_all_tools():
    """
    Return all available tools for LangGraph agent
    
    Returns:
        list: List of tool functions that can be bound to LLM
    """
    tools = []
    
    if set_reminder:
        tools.append(set_reminder)
    if get_reminders:
        tools.append(get_reminders)
    if save_observation:
        tools.append(save_observation)
    if query_memories:
        tools.append(query_memories)
    if open_application:
        tools.append(open_application)
    
    return tools


__all__ = [
    'set_reminder',
    'get_reminders',
    'complete_reminder',
    'save_observation',
    'query_memories',
    'open_application',
    'system_command',
    'resolve_site_or_search',
    'get_all_tools',
]
```

---

## PHASE 7: VERIFY REORGANIZATION

**Execute:**

```powershell
cd D:\ARCHER_SWARM

# Verify structure
Get-ChildItem -Recurse -Directory | Select-Object FullName

# Count Python files in each area
Write-Host "Backend files:" (Get-ChildItem backend -Recurse -Filter "*.py" | Measure-Object).Count
Write-Host "GUI files:" (Get-ChildItem gui -Filter "*.py" | Measure-Object).Count
Write-Host "Script files:" (Get-ChildItem scripts -Filter "*.py" | Measure-Object).Count

# Verify __init__.py files exist
Get-ChildItem -Recurse -Filter "__init__.py" | Measure-Object | Select-Object Count
# Should be 10 files
```

**Expected counts:**
- Backend Python files: ~34
- GUI Python files: ~9
- Script Python files: ~2
- __init__.py files: ~10

---

## PHASE 8: UPDATE IMPORTS

Now update all import statements following the same patterns from the original IMPORT_UPDATE_INSTRUCTIONS.md:

### Update Pattern:
```python
# OLD
from schemas import X
from master_graph import Y
from memory_ops import Z

# NEW
from core.models.schemas import X
from core.mcp.master_graph import Y
from core.tools.memory_ops import Z
```

### Files to Update (in order):

1. **backend\core\models\schemas.py** - Check for any internal imports
2. **backend\core\mcp\quality_gate.py** - Update: `from schemas` → `from core.models.schemas`
3. **backend\core\mcp\master_graph.py** - Update all imports
4. **backend\core\tools\reminders.py** - Update: `from database_manager` → `from core.database_manager`
5. **backend\core\tools\memory_ops.py** - Update imports
6. **backend\core\tools\pc_control.py** - Update: `from site_resolver` → `from core.tools.site_resolver`
7. **backend\core\agents\observer_daemon.py** - Update imports
8. **backend\core\agents\observer.py** - Update imports
9. **backend\core\services\*.py** - Update MCP imports
10. **backend\core\database_manager.py** - Check for schema imports
11. **backend\core\state_manager.py** - Update imports
12. **backend\core\memory_integration.py** - Update imports
13. **backend\core\events.py, filter.py, memory.py** - Check and update
14. **backend\main.py** - Verify imports

### Test After Each File:
```powershell
cd D:\ARCHER_SWARM\backend
python -c "from core.mcp.master_graph import mcp_app; print('✓ Import OK')"
```

---

## PHASE 9: FINAL VERIFICATION

```powershell
cd D:\ARCHER_SWARM\backend

# Test all critical imports
python -c "
from core.models.schemas import RoutingDecision, UserObservation
from core.mcp.master_graph import mcp_app
from core.mcp.quality_gate import gate_session
from core.tools import get_all_tools
from core.database_manager import DatabaseManager
from main import app
print('✓ All imports successful')
"
```

---

## PHASE 10: TEST DOCKER BUILD

```powershell
cd D:\ARCHER_SWARM

docker-compose build archer-backend
```

Should complete without errors.

---

## COMPLETION CHECKLIST

- [ ] Phase 1: Backup created successfully
- [ ] Phase 2: Directory structure created
- [ ] Phase 3: __init__.py files created
- [ ] Phase 4: All files moved to new locations
- [ ] Phase 5: Dockerfile created
- [ ] Phase 6: tools/__init__.py created with exports
- [ ] Phase 7: Structure verified (counts match)
- [ ] Phase 8: All imports updated
- [ ] Phase 9: Import verification passes
- [ ] Phase 10: Docker builds successfully

---

## ROLLBACK PROCEDURE (If Needed)

If something goes wrong:

```powershell
# Stop and remove current attempt
Remove-Item -Path "D:\ARCHER_SWARM" -Recurse -Force

# Restore from backup
Copy-Item -Path "D:\ARCHER_SWARM_BACKUP_20251230" -Destination "D:\ARCHER_SWARM" -Recurse
```

---

## REPORTING

When complete, provide:

```
REORGANIZATION COMPLETE

Structure: [VERIFIED/FAILED]
Files Moved: [COUNT]
Imports Updated: [COUNT]
Import Tests: [PASSED/FAILED]
Docker Build: [SUCCESS/FAILED]

Issues: [LIST ANY PROBLEMS]
Status: [READY/NEEDS REVIEW]
```

---

END OF INSTRUCTIONS
