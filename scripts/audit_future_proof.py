#scripts/audit_future_proof.py 
import sys
import os
import importlib.metadata
import subprocess
import platform
from packaging import version

# --- MASTER COMPATIBILITY MATRIX ---
# The "Law" for ARCHER's entire lifecycle on an RTX 5080
REQUIREMENTS = {
    # --- CORE & HARDWARE (Phase 1) ---
    "python": {"min": "3.10", "max": "3.13"},
    "torch": {"min": "2.6.0", "reason": "Required for RTX 5080 (Blackwell)"},
    "torchaudio": {"min": "2.6.0", "reason": "Must match PyTorch Nightly"},
    "numpy": {"max": "2.0.0", "reason": "openWakeWord/SpeechBrain crash on numpy 2.x"},
    
    # --- VOICE STACK (Phase 1) ---
    "openwakeword": {"min": "0.6.0"},
    "sounddevice": {"min": "0.4.0"},
    "speechbrain": {"min": "1.0.0", "patch_required": True},
    "webrtcvad": {"present": True},
    
    # --- VISION STACK (Phase 2) ---
    "opencv-python": {"min": "4.5.0"},
    "mediapipe": {"min": "0.10.0", "reason": "Pose estimation"},
    "deepface": {"min": "0.0.75", "reason": "Emotion detection"},
    "tf-keras": {"present": True, "reason": "DeepFace backend"},
    
    # --- FINANCE & INTELLIGENCE (Phase 3) ---
    "pandas": {"min": "2.0.0"},
    "yfinance": {"present": True},
    "ta-lib": {"present": True, "warn": "Needs C++ build tools"},
    "chromadb": {"min": "0.4.0", "reason": "Vector Memory"},
    
    # --- ORCHESTRATION ---
    "langgraph": {"present": True},
    "pydantic": {"min": "2.0.0"}
}

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def get_installed_version(package):
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return None

def check_gpu():
    print(f"\n{YELLOW}=== GPU COMPATIBILITY CHECK (RTX 5080) ==={RESET}")
    try:
        import torch
        print(f"PyTorch Version: {torch.__version__}")
        
        if not torch.cuda.is_available():
            print(f"{RED}❌ GPU NOT DETECTED by PyTorch.{RESET}")
            print(f"   Reason: You are likely running the CPU-only build.")
            return False
            
        device_count = torch.cuda.device_count()
        device_name = torch.cuda.get_device_name(0)
        capability = torch.cuda.get_device_capability(0)
        
        print(f"Detected GPU: {GREEN}{device_name}{RESET}")
        print(f"Compute Capability: {capability}")
        
        if "5080" in device_name and "dev" not in torch.__version__:
             print(f"{YELLOW}⚠️  WARNING: RTX 5080 detected but not running Nightly PyTorch.{RESET}")
             print("   You may experience crashes. Recommended: torch>=2.6.0.dev")
        else:
             print(f"{GREEN}✅ GPU Driver negotiation successful.{RESET}")
             
        # Test Tensor Cores (Small matmul)
        try:
            x = torch.randn(1024, 1024).cuda()
            y = torch.matmul(x, x)
            print(f"{GREEN}✅ Tensor Core Smoke Test Passed.{RESET}")
        except Exception as e:
            print(f"{RED}❌ Tensor Core computation failed: {e}{RESET}")
            return False
            
        return True
    except ImportError:
        print(f"{RED}❌ PyTorch not installed.{RESET}")
        return False

def check_patch_speechbrain():
    # Specifically checks if the user applied the 'list_audio_backends' fix
    try:
        import speechbrain.utils.torch_audio_backend as sb_backend
        # We read the file source to see if it was patched
        src = open(sb_backend.__file__, 'r').read()
        if '["ffmpeg"] # Patched' in src:
            return True
        return False
    except (ImportError, AttributeError, FileNotFoundError):
        return False

def run_audit():
    print(f"{GREEN}=== ARCHER SYSTEM-WIDE FUTURE PROOFING AUDIT ==={RESET}")
    
    # 1. Python Version
    py_ver = platform.python_version()
    print(f"Python Kernel: {py_ver}")
    
    # 2. Dependency Matrix
    print(f"\n{YELLOW}=== DEPENDENCY MATRIX ==={RESET}")
    all_passed = True
    
    for pkg, constraints in REQUIREMENTS.items():
        installed = get_installed_version(pkg)
        status = f"{RED}MISSING{RESET}"
        
        if installed:
            status = f"{GREEN}{installed}{RESET}"
            # Check Max
            if "max" in constraints and version.parse(installed) >= version.parse(constraints["max"]):
                status = f"{RED}{installed} (Too New! Needs < {constraints['max']}){RESET}"
                all_passed = False
            # Check Min
            elif "min" in constraints and version.parse(installed) < version.parse(constraints["min"]):
                status = f"{RED}{installed} (Too Old! Needs >= {constraints['min']}){RESET}"
                all_passed = False
            
            # Check Patch
            if constraints.get("patch_required"):
                if not check_patch_speechbrain():
                    status += f" {RED}(UNPATCHED for Torch Nightly){RESET}"
                    all_passed = False
                else:
                    status += f" {GREEN}(Patched){RESET}"
        else:
            if constraints.get("present"):
                all_passed = False
            else:
                status = f"{YELLOW}Not Installed (Phase {constraints.get('phase', 'Future')}){RESET}"

        # Print row
        spacer = " " * (20 - len(pkg))
        reason = f"| {constraints.get('reason', '')}" if constraints.get('reason') else ""
        print(f"{pkg}{spacer}: {status} {reason}")

    # 3. GPU Check
    gpu_ok = check_gpu()
    
    # 4. System Libs Check
    print(f"\n{YELLOW}=== SYSTEM DRIVERS (WSL) ==={RESET}")
    libs = ["libsndfile1", "libportaudio2", "ffmpeg"]
    for lib in libs:
        res = subprocess.run(f"dpkg -l {lib}", shell=True, capture_output=True, text=True)
        if "ii" in res.stdout:
             print(f"{lib:<20}: {GREEN}INSTALLED{RESET}")
        else:
             print(f"{lib:<20}: {RED}MISSING (sudo apt install {lib}){RESET}")
             all_passed = False

    print(f"\n{YELLOW}=== FINAL VERDICT ==={RESET}")
    if all_passed and gpu_ok:
        print(f"{GREEN}✅ SYSTEM IS FUTURE-PROOF.{RESET}")
    else:
        print(f"{RED}❌ SYSTEM NEEDS REPAIR.{RESET} See red items above.")

if __name__ == "__main__":
    run_audit()
