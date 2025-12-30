import os
import sys
import json
import ast
import importlib.util
import subprocess
import numpy as np
from pathlib import Path
from dotenv import load_dotenv

# --- COLORS ---
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def log(header, status, msg):
    symbol = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
    color = GREEN if status == "PASS" else RED if status == "FAIL" else YELLOW
    print(f"{symbol} {color}[{header}] {msg}{RESET}")

def audit_infrastructure():
    print(f"\n{YELLOW}=== 1. INFRASTRUCTURE AUDIT ==={RESET}")
    required_files = [
        "README.md", "CLAUDE.md", "project_state.json", ".env",
        "src/main.py", "src/requirements.txt"
    ]
    required_dirs = ["logs", "models", "src", "scripts"]
    
    all_pass = True
    for f in required_files:
        if os.path.exists(f):
            log("FILE", "PASS", f"Found {f}")
        else:
            log("FILE", "FAIL", f"Missing {f}")
            all_pass = False
            
    for d in required_dirs:
        if os.path.exists(d):
            log("DIR", "PASS", f"Found directory {d}/")
        else:
            log("DIR", "FAIL", f"Missing directory {d}/")
            all_pass = False
            
    # Validate State JSON
    try:
        with open("project_state.json", "r") as f:
            json.load(f)
        log("JSON", "PASS", "project_state.json is valid JSON")
    except Exception as e:
        log("JSON", "FAIL", f"project_state.json is corrupted: {e}")
        all_pass = False
        
    return all_pass

def audit_configuration():
    print(f"\n{YELLOW}=== 2. CONFIGURATION INTEGRITY AUDIT ==={RESET}")
    # 1. Extract required env vars from code
    required_vars = set()
    src_path = Path("src")
    
    for file in src_path.rglob("*.py"):
        try:
            content = file.read_text(encoding="utf-8")
            tree = ast.parse(content)
            for node in ast.walk(tree):
                # Look for os.environ.get('VAR') or os.getenv('VAR') or os.environ['VAR']
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Attribute) and node.func.attr in ['getenv', 'get']:
                        if len(node.args) > 0 and isinstance(node.args[0], ast.Constant):
                            required_vars.add(node.args[0].value)
                if isinstance(node, ast.Subscript):
                    if isinstance(node.slice, ast.Constant): # Python < 3.9 might differ
                        required_vars.add(node.slice.value)
        except Exception:
            pass

    # 2. Check against .env
    load_dotenv()
    all_pass = True
    
    # Manually add known criticals that AST might miss
    manual_criticals = {
        "WAKE_WORD_MODEL_PATHS", "WAKE_WORD_THRESHOLD", 
        "VAD_ENERGY_THRESHOLD", "GOOGLE_API_KEY"
    }
    required_vars.update(manual_criticals)

    for var in required_vars:
        val = os.getenv(var)
        if val:
            log("ENV", "PASS", f"Variable '{var}' is set.")
        else:
            # Ignore some common defaults that might be handled in code
            if var not in ["PATH", "HOME"]: 
                log("ENV", "FAIL", f"Variable '{var}' is missing from .env but used in code!")
                all_pass = False
    return all_pass

def audit_dependencies():
    print(f"\n{YELLOW}=== 3. RUNTIME DEPENDENCY AUDIT ==={RESET}")
    # Check importability of critical libs
    critical_libs = [
        "torch", "torchaudio", "openwakeword", "speechbrain", 
        "webrtcvad", "sounddevice", "numpy", "dotenv"
    ]
    
    all_pass = True
    for lib in critical_libs:
        try:
            if lib == "webrtcvad": lib = "webrtcvad" # import name matches
            if lib == "dotenv": lib = "dotenv"
            
            if importlib.util.find_spec(lib) is not None:
                log("LIB", "PASS", f"Library '{lib}' is installed.")
            else:
                log("LIB", "FAIL", f"Library '{lib}' is MISSING.")
                all_pass = False
        except Exception as e:
            log("LIB", "FAIL", f"Library '{lib}' crashed on check: {e}")
            all_pass = False
    return all_pass

def audit_logic_static():
    print(f"\n{YELLOW}=== 4. STATIC CODE ANALYSIS (PYLINT) ==={RESET}")
    # Run pylint only on critical errors (E) to avoid noise
    try:
        result = subprocess.run(
            ["pylint", "--errors-only", "src/"], 
            capture_output=True, text=True
        )
        if result.returncode == 0:
            log("LINT", "PASS", "No critical syntax/logic errors found.")
            return True
        else:
            print(result.stdout)
            log("LINT", "FAIL", "Critical code errors detected (see above).")
            return False
    except FileNotFoundError:
        log("LINT", "WARN", "Pylint not installed. Skipping static analysis.")
        return True

def audit_integration_mock():
    print(f"\n{YELLOW}=== 5. INTEGRATION & DATA FLOW AUDIT ==={RESET}")
    sys.path.append(os.path.join(os.getcwd(), "src"))
    
    try:
        from voice.voice_pipeline import VoicePipeline
        
        print("   -> Instantiating VoicePipeline...", end="")
        pipeline = VoicePipeline()
        print(f" {GREEN}OK{RESET}")
        
        print("   -> Mocking Audio Data Injection...", end="")
        # Simulate audio callback with silence
        fake_audio = np.zeros(480, dtype=np.int16) # 30ms @ 16khz
        
        # This tests the connection: Pipeline -> VAD -> WakeWord
        # If arguments are mismatched, this WILL crash
        pipeline._audio_callback(fake_audio, None, None, None)
        print(f" {GREEN}OK (Data flowed through VAD and WakeWord without crashing){RESET}")
        
        log("FLOW", "PASS", "Voice Pipeline Integration verified.")
        return True
        
    except TypeError as e:
        print(f" {RED}CRASH{RESET}")
        log("FLOW", "FAIL", f"Argument Mismatch: {e}")
        return False
    except Exception as e:
        print(f" {RED}CRASH{RESET}")
        log("FLOW", "FAIL", f"Runtime Error: {e}")
        return False

def main():
    print(f"{GREEN}=== ARCHER GRAND AUDITOR ==={RESET}")
    
    infra = audit_infrastructure()
    config = audit_configuration()
    deps = audit_dependencies()
    lint = audit_logic_static()
    integ = audit_integration_mock()
    
    print(f"\n{YELLOW}=== FINAL VERDICT ==={RESET}")
    if infra and config and deps and lint and integ:
        print(f"{GREEN}✅ SYSTEM HEALTHY. READY FOR IGNITION.{RESET}")
        sys.exit(0)
    else:
        print(f"{RED}❌ SYSTEM UNSAFE. FIX ERRORS ABOVE BEFORE RUNNING.{RESET}")
        sys.exit(1)

if __name__ == "__main__":
    main()
