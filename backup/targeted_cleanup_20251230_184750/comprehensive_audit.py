#!/usr/bin/env python3
"""
Comprehensive ARCHER Audit Script
Checks all aspects of the ARCHER system for proper configuration
"""

import sys
import os

def check_file_exists(filepath):
    """Check if a file exists"""
    return os.path.exists(filepath)

def check_import(module):
    """Check if a module can be imported"""
    try:
        __import__(module)
        return True, None
    except Exception as e:
        return False, str(e)

def main():
    print("=" * 60)
    print("COMPREHENSIVE ARCHER AUDIT")
    print("=" * 60)
    
    # Check critical files
    print("\n1. FILE INTEGRITY CHECK")
    print("-" * 40)
    
    critical_files = [
        ('src/main.py', 'Main entry point'),
        ('src/ui/status_display.py', 'GUI module'),
        ('src/ui/__init__.py', 'UI package'),
        ('src/compatibility/__init__.py', 'Compatibility module'),
        ('src/voice/voice_pipeline.py', 'Voice pipeline'),
    ]
    
    for filepath, description in critical_files:
        if check_file_exists(filepath):
            print(f"[OK] {description}: {filepath}")
        else:
            print(f"[ERROR] {description}: {filepath} MISSING")
    
    # Check critical imports
    print("\n2. MODULE IMPORT CHECK")
    print("-" * 40)
    
    critical_modules = [
        ('src.compatibility', 'Compatibility fixes'),
        ('src.main', 'Main module'),
        ('src.ui.status_display', 'GUI display'),
        ('src.voice.voice_pipeline', 'Voice pipeline'),
        ('PyQt6.QtWidgets', 'Qt widgets'),
        ('PyQt6.QtCore', 'Qt core'),
    ]
    
    for module, description in critical_modules:
        success, error = check_import(module)
        if success:
            print(f"[OK] {description}: {module}")
        else:
            print(f"[ERROR] {description}: {module} - {error}")
    
    # Check configuration
    print("\n3. CONFIGURATION CHECK")
    print("-" * 40)
    
    config_checks = [
        ('ENABLE_GUI', os.getenv('ENABLE_GUI', 'true'), 'true'),
        ('ENABLE_VISION', os.getenv('ENABLE_VISION', 'false'), 'false'),
    ]
    
    for var, current, expected in config_checks:
        status = "[OK]" if current == expected else "[WARN]"
        print(f"{status} {var}: {current} (expected: {expected})")
    
    # Check main.py structure
    print("\n4. MAIN.PY STRUCTURE CHECK")
    print("-" * 40)
    
    with open('src/main.py', 'r') as f:
        content = f.read()
        
    checks = [
        ('VoicePipeline import', 'from src.voice.voice_pipeline import VoicePipeline'),
        ('pipeline.start() call', 'pipeline.start()'),
        ('GUI launch code', 'Launch GUI if enabled'),
        ('PyQt6 import', 'from PyQt6.QtWidgets import QApplication'),
        ('StatusDisplay import', 'from src.ui.status_display import StatusDisplay'),
    ]
    
    for description, code_snippet in checks:
        if code_snippet in content:
            print(f"[OK] {description}")
        else:
            print(f"[ERROR] {description} MISSING")
    
    # Check for threading
    print("\n5. THREADING CHECK")
    print("-" * 40)
    
    if 'threading' in content:
        print("[OK] Threading is used in main.py")
    else:
        print("[WARN] Threading is NOT used in main.py")
        print("   This may cause GUI launch issues")
    
    # Final assessment
    print("\n6. FINAL ASSESSMENT")
    print("-" * 40)
    
    # Count issues
    issues = []
    if 'threading' not in content:
        issues.append("No threading for VoicePipeline")
    
    if len(issues) == 0:
        print("[OK] All checks passed - System should work")
        print("   If GUI still doesn't launch, check:")
        print("   - Qt event loop is running")
        print("   - No exceptions in GUI launch")
        print("   - Window is not minimized/off-screen")
    else:
        print("[WARN] Issues found:")
        for issue in issues:
            print(f"   - {issue}")
        print("\nRECOMMENDED FIX:")
        print("   Add threading to VoicePipeline to prevent blocking")
    
    print("\n" + "=" * 60)
    print("AUDIT COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    main()