# ARCHER Import Fix Procedure - 24DEC2025

## Executive Summary

This document provides step-by-step instructions to fix the import issues preventing ARCHER from launching. The primary problem is redundant imports causing variable shadowing, not missing imports.

## Problem Analysis

### Root Cause
- **Issue**: `UnboundLocalError: cannot access local variable 'threading'`
- **Location**: `src/main.py`, line 207
- **Root Cause**: Redundant imports causing variable shadowing

### Current State
- ✅ `threading` and `sys` are properly imported at top of file (lines 8-11)
- ❌ Redundant `import threading` on line 135 (shadows the module)
- ❌ Redundant `import sys` on line 220 (shadows the module)

## Step-by-Step Fix Procedure

### Step 1: Backup Current File
```bash
# Create backup of main.py
cd /mnt/d/ARCHER_SWARM
cp src/main.py src/main.py.backup_$(date +%Y%m%d)
```

### Step 2: Remove Redundant Imports

**File**: `src/main.py`

**Change 1**: Remove redundant `threading` import (Line 135)
```python
# BEFORE (lines 133-137):
try:
    from src.health_check import app
    import threading  # ❌ REMOVE THIS LINE

    health_thread = threading.Thread(
        target=lambda: app.run(host="0.0.0.0", port=5001, debug=False),
        daemon=True,
        name="HealthCheckServer",
    )

# AFTER (lines 133-136):
try:
    from src.health_check import app
    # ✅ threading already imported at top of file

    health_thread = threading.Thread(
        target=lambda: app.run(host="0.0.0.0", port=5001, debug=False),
        daemon=True,
        name="HealthCheckServer",
    )
```

**Change 2**: Remove redundant `sys` import (Line 220)
```python
# BEFORE (lines 218-222):
if gui_enabled:
    try:
        logger.info("Launching GUI interface...")
        import sys  # ❌ REMOVE THIS LINE

        # Create Qt application
        app = QApplication(sys.argv)

# AFTER (lines 218-221):
if gui_enabled:
    try:
        logger.info("Launching GUI interface...")
        # ✅ sys already imported at top of file

        # Create Qt application
        app = QApplication(sys.argv)
```

### Step 3: Verify No Variable Shadowing

Check that no variables are named `threading` or `sys`:
```bash
# Search for potential shadowing
cd /mnt/d/ARCHER_SWARM
grep -n "threading =" src/main.py
grep -n "sys =" src/main.py
```

**Expected Result**: No matches found (no variable shadowing)

### Step 4: Test the Fixes

**Test 1**: Verify imports work
```bash
cd /mnt/d/ARCHER_SWARM
python3 -c "
import src.main
print('✅ Imports successful')
print('threading available:', 'threading' in dir(src.main))
print('sys available:', 'sys' in dir(src.main))
"
```

**Expected Output**:
```
✅ Imports successful
threading available: True
sys available: True
```

**Test 2**: Test VoicePipeline thread creation
```bash
cd /mnt/d/ARCHER_SWARM
python3 -c "
import src.main
import threading
try:
    test_thread = threading.Thread(target=lambda: None, daemon=True)
    print('✅ Thread creation successful')
except Exception as e:
    print(f'❌ Thread creation failed: {e}')
"
```

**Expected Output**:
```
✅ Thread creation successful
```

### Step 5: Full Launch Test

```bash
cd /mnt/d/ARCHER_SWARM
python3 -c "import src.compatibility; from src.main import main; main()"
```

**Expected Behavior**:
- ✅ Application launches without import errors
- ✅ VoicePipeline thread starts successfully
- ✅ GUI appears (if ENABLE_GUI=true)
- ✅ No `UnboundLocalError` exceptions

## Verification Checklist

- [ ] Backup created
- [ ] Redundant `threading` import removed (line 135)
- [ ] Redundant `sys` import removed (line 220)
- [ ] No variable shadowing confirmed
- [ ] Import test successful
- [ ] Thread creation test successful
- [ ] Full launch test successful

## Potential Issues and Solutions

### Issue 1: "Module not found" errors
**Solution**: Ensure all dependencies are installed
```bash
pip install -r src/requirements.txt
```

### Issue 2: GUI display problems
**Solution**: Configure X11 forwarding for Docker
```bash
xhost +local:docker
```

### Issue 3: Missing health_check module
**Solution**: Create dummy health_check module
```bash
mkdir -p src/health_check
echo "from flask import Flask; app = Flask(__name__)" > src/health_check/__init__.py
```

## Impact Assessment

### Positive Impacts
- ✅ Fixes launch failure
- ✅ No new dependencies added
- ✅ No breaking changes
- ✅ Maintains existing functionality

### Risk Assessment
- **Risk Level**: LOW
- **Confidence**: HIGH
- **Reversibility**: EASY (backup available)

## Rollback Procedure

If issues occur:
```bash
# Restore from backup
cd /mnt/d/ARCHER_SWARM
cp src/main.py.backup_$(date +%Y%m%d) src/main.py
```

## Success Criteria

1. ✅ Application launches without import errors
2. ✅ VoicePipeline thread starts successfully
3. ✅ GUI appears when enabled
4. ✅ No regression in existing functionality
5. ✅ All tests pass

## Next Steps After Fix

1. Install missing dependencies (`psutil`, `webrtcvad`)
2. Configure Docker with proper X11 forwarding
3. Test LM Studio connectivity
4. Verify TTS engine selection
5. Full system integration test

**Estimated Time**: 30-60 minutes for complete fix and verification.