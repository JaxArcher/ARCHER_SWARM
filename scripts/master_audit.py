import os
import sys
import pkg_resources
import importlib.util
from pathlib import Path
from dotenv import load_dotenv
from colorama import init, Fore, Style

# Initialize Colorama
init(autoreset=True)

def print_status(stage, status, message):
    symbol = "✅" if status == "PASS" else "❌"
    color = Fore.GREEN if status == "PASS" else Fore.RED
    print(f"{symbol} {Style.BRIGHT}{stage:<20}{Style.RESET_ALL} : {color}{message}")

def check_env_var(key, required=True, is_path=False):
    value = os.getenv(key)
    if not value:
        if required:
            return "FAIL", f"Missing required variable: {key}"
        return "WARN", f"Missing optional variable: {key}"
    
    if is_path:
        # Handle comma-separated paths
        paths = value.split(',')
        for p in paths:
            path_obj = Path(p.strip())
            if not path_obj.exists():
                return "FAIL", f"Path in {key} does not exist: {path_obj}"
    
    return "PASS", f"Found {key}: {value}"

def check_library(package, import_name=None):
    import_name = import_name or package
    try:
        # Try importing
        if importlib.util.find_spec(import_name) is None:
             return "FAIL", f"Module '{import_name}' not found (pip install {package})"
        return "PASS", f"Library '{package}' installed"
    except Exception as e:
        return "FAIL", f"Error checking '{package}': {e}"

def check_audio_device():
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        if len(devices) == 0:
            return "FAIL", "No audio devices found (WSL Mic issue?)"
        
        # Look for input channels
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        if not input_devices:
            return "FAIL", "No INPUT devices found (Microphone missing)"
            
        return "PASS", f"Found {len(input_devices)} input devices"
    except Exception as e:
        return "FAIL", f"Audio system crash: {e}"

def run_audit():
    print(f"{Fore.CYAN}=== ARCHER MASTER AUDIT SYSTEM ==={Style.RESET_ALL}\n")
    
    # 1. LOAD ENVIRONMENT
    project_root = Path(__file__).resolve().parents[1]
    env_path = project_root / ".env"
    
    if not env_path.exists():
        print_status("ENV FILE", "FAIL", f".env file not found at {env_path}")
        return
    
    load_dotenv(env_path)
    print_status("ENV FILE", "PASS", f"Loaded .env from {env_path}")

    # 2. CHECK CRITICAL CONFIG (The cause of your error)
    print(f"\n{Fore.YELLOW}--- CONFIGURATION AUDIT ---")
    
    # Wake Word Config
    status, msg = check_env_var("WAKE_WORD_MODEL_PATHS", required=True, is_path=True)
    print_status("CFG: WAKE PATHS", status, msg)
    
    status, msg = check_env_var("WAKE_WORD_NAMES", required=True)
    print_status("CFG: WAKE NAMES", status, msg)
    
    status, msg = check_env_var("WAKE_WORD_THRESHOLD", required=True)
    print_status("CFG: THRESHOLD", status, msg)

    # 3. CHECK DEPENDENCIES
    print(f"\n{Fore.YELLOW}--- LIBRARY AUDIT ---")
    libs = [
        ("openwakeword", "openwakeword"),
        ("sounddevice", "sounddevice"),
        ("numpy", "numpy"),
        ("onnxruntime-gpu", "onnxruntime"),
        ("colorama", "colorama"),
        ("python-dotenv", "dotenv")
    ]
    
    for pkg, imp in libs:
        status, msg = check_library(pkg, imp)
        print_status(f"LIB: {pkg}", status, msg)

    # 4. CHECK AUDIO HARDWARE
    print(f"\n{Fore.YELLOW}--- HARDWARE AUDIT ---")
    status, msg = check_audio_device()
    print_status("AUDIO DEVICE", status, msg)

    print(f"\n{Fore.CYAN}=== AUDIT COMPLETE ==={Style.RESET_ALL}")

if __name__ == "__main__":
    run_audit()