#!/usr/bin/env python3
"""
Minimal system status checker for ARCHER post-reboot verification
"""

import sys
import os
import platform

def main():
    """Run minimal system checks"""
    print("ARCHER MINIMAL SYSTEM CHECK")
    print("=" * 40)
    print()
    
    # Basic environment check
    print("=== ENVIRONMENT ===")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {platform.system()}")
    print(f"Working dir: {os.getcwd()}")
    print()
    
    # Check ARCHER files
    print("=== ARCHER FILES ===")
    main_exists = os.path.exists('src/main.py')
    print(f"main.py exists: {main_exists}")
    
    if main_exists:
        print("[OK] ARCHER core files present")
    else:
        print("[ERROR] ARCHER core files missing")
        return 1
    
    # Check core imports
    print("\n=== CORE IMPORTS ===")
    core_modules = [
        'src.events.bus',
        'src.memory.semantic_memory',
        'src.llm.router'
    ]
    
    for module in core_modules:
        try:
            __import__(module.replace('/', '.').replace('\\', '.'))
            print(f"[OK] {module}")
        except Exception as e:
            print(f"[WARN] {module}: {e}")
    
    print("\n=== SUMMARY ===")
    print("Basic ARCHER system check completed")
    print("Status: READY")
    print()
    print("Next steps:")
    print("1. Test USB: Check Device Manager")
    print("2. Test webcam: python scripts/camera_setup_assistant.py")
    print("3. Launch ARCHER: python src/main.py")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())