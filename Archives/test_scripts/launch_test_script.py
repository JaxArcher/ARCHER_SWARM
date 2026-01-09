#!/usr/bin/env python3
"""
ARCHER Launch Test Script
Systematically tests and fixes dependency issues
"""

import sys
import os
import subprocess
import platform
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('launch_test.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def run_command(command, description=""):
    """Run a command and return success status"""
    logger.info(f"🚀 {description}")
    logger.info(f"Running: {command}")
    
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            check=True,
            capture_output=True,
            text=True
        )
        logger.info(f"✅ Success: {description}")
        logger.debug(f"Output: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed: {description}")
        logger.error(f"Error: {e.stderr}")
        return False

def test_environment():
    """Test basic environment setup"""
    logger.info("=" * 60)
    logger.info("ENVIRONMENT TEST")
    logger.info("=" * 60)
    
    tests = [
        ("python --version", "Python installation"),
        ("pip --version", "PIP installation"),
        ("git --version", "Git installation"),
    ]
    
    results = []
    for cmd, desc in tests:
        results.append(run_command(cmd, desc))
    
    return all(results)

def setup_virtual_environment():
    """Set up clean virtual environment"""
    logger.info("=" * 60)
    logger.info("VIRTUAL ENVIRONMENT SETUP")
    logger.info("=" * 60)
    
    # Remove old environment
    if os.path.exists('.venv'):
        logger.info("Removing old virtual environment...")
        import shutil
        shutil.rmtree('.venv', ignore_errors=True)
    
    # Create new environment
    success = run_command(
        "python -m venv .venv",
        "Creating new virtual environment"
    )
    
    if success:
        # Determine activate command based on OS
        if platform.system() == 'Windows':
            activate_cmd = ".\.venv\Scripts\activate"
        else:
            activate_cmd = "source .venv/bin/activate"
        
        logger.info(f"Virtual environment created successfully")
        logger.info(f"Activate with: {activate_cmd}")
    
    return success

def install_minimal_dependencies():
    """Install minimal dependencies"""
    logger.info("=" * 60)
    logger.info("INSTALLING MINIMAL DEPENDENCIES")
    logger.info("=" * 60)
    
    # Determine activate command
    if platform.system() == 'Windows':
        activate_cmd = ".\.venv\Scripts\activate &&"
    else:
        activate_cmd = "source .venv/bin/activate &&"
    
    # Install dependencies
    commands = [
        (f"{activate_cmd} pip install --upgrade pip", "Upgrading pip"),
        (f"{activate_cmd} pip install wheel setuptools", "Installing wheel and setuptools"),
        (f"{activate_cmd} pip install -r requirements_minimal.txt", "Installing minimal requirements"),
    ]
    
    results = []
    for cmd, desc in commands:
        results.append(run_command(cmd, desc))
    
    return all(results)

def configure_environment():
    """Configure environment variables"""
    logger.info("=" * 60)
    logger.info("CONFIGURING ENVIRONMENT")
    logger.info("=" * 60)
    
    # Create .env file if it doesn't exist
    if not os.path.exists('.env'):
        logger.info("Creating .env file from template")
        if os.path.exists('.env.example'):
            import shutil
            shutil.copy('.env.example', '.env')
            logger.info("✅ .env file created from .env.example")
        else:
            # Create minimal .env file
            with open('.env', 'w') as f:
                f.write("# ARCHER Configuration\n")
                f.write("# Minimal configuration for GUI-LLM launch\n\n")
                f.write("# LLM Configuration\n")
                f.write("OLLAMA_URL=http://localhost:11434\n")
                f.write("OLLAMA_MODEL=llama3:8b\n\n")
                f.write("# GUI Configuration\n")
                f.write("ENABLE_GUI=true\n\n")
                f.write("# Vision Configuration (disabled to avoid conflicts)\n")
                f.write("ENABLE_VISION=false\n\n")
                f.write("# Voice Configuration\n")
                f.write("ENABLE_ADVANCED_VOICE=false\n")
            logger.info("✅ Minimal .env file created")
    
    # Ensure vision is disabled
    env_content = ""
    with open('.env', 'r') as f:
        env_content = f.read()
    
    if 'ENABLE_VISION=true' in env_content:
        env_content = env_content.replace('ENABLE_VISION=true', 'ENABLE_VISION=false')
        with open('.env', 'w') as f:
            f.write(env_content)
        logger.info("✅ Disabled vision system in .env")
    
    return True

def test_component_imports():
    """Test individual component imports"""
    logger.info("=" * 60)
    logger.info("TESTING COMPONENT IMPORTS")
    logger.info("=" * 60)
    
    # Determine activate command
    if platform.system() == 'Windows':
        activate_cmd = ".\.venv\Scripts\activate &&"
    else:
        activate_cmd = "source .venv/bin/activate &&"
    
    # Test each component
    tests = [
        (f"{activate_cmd} python3 -c \"import sys; sys.path.insert(0, 'src'); from src.response_handler import ResponseHandler; print('✅ ResponseHandler OK')\"", "Response Handler"),
        (f"{activate_cmd} python3 -c \"import sys; sys.path.insert(0, 'src'); from src.ui.archer_gui import ARCHERGUI; print('✅ ARCHERGUI OK')\"", "GUI System"),
        (f"{activate_cmd} python3 -c \"import sys; sys.path.insert(0, 'src'); from src.llm.router import LLMRouter; print('✅ LLMRouter OK')\"", "LLM Router"),
        (f"{activate_cmd} python3 -c \"import PyQt6; print('✅ PyQt6 OK')\"", "PyQt6"),
        (f"{activate_cmd} python3 -c \"import torch; print('✅ Torch OK'); print('Torch version:', torch.__version__)\"", "Torch"),
        (f"{activate_cmd} python3 -c \"import httpx; print('✅ httpx OK')\"", "httpx"),
        (f"{activate_cmd} python3 -c \"import fastapi; print('✅ FastAPI OK')\"", "FastAPI"),
    ]
    
    results = []
    for cmd, desc in tests:
        results.append(run_command(cmd, f"Testing {desc}"))
    
    return all(results)

def launch_archer():
    """Attempt to launch ARCHER"""
    logger.info("=" * 60)
    logger.info("LAUNCHING ARCHER")
    logger.info("=" * 60)
    
    # Determine activate command
    if platform.system() == 'Windows':
        activate_cmd = ".\.venv\Scripts\activate &&"
    else:
        activate_cmd = "source .venv/bin/activate &&"
    
    # Set environment variables
    if platform.system() == 'Windows':
        env_cmd = "$env:ENABLE_VISION='false'; $env:ENABLE_ADVANCED_VOICE='false';"
    else:
        env_cmd = "export ENABLE_VISION=false; export ENABLE_ADVANCED_VOICE=false;"
    
    # Launch ARCHER
    launch_cmd = f"{activate_cmd} {env_cmd} python src/main.py"
    
    logger.info("🚀 Attempting to launch ARCHER...")
    logger.info(f"Command: {launch_cmd}")
    
    try:
        # Run ARCHER in a subprocess
        process = subprocess.Popen(
            launch_cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Read output in real-time
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                logger.info(output.strip())
        
        return_code = process.poll()
        
        if return_code == 0:
            logger.info("✅ ARCHER launched successfully!")
            return True
        else:
            error = process.stderr.read()
            logger.error(f"❌ ARCHER launch failed with code {return_code}")
            logger.error(f"Error output: {error}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Exception during launch: {e}")
        return False

def create_launch_bat():
    """Create Windows batch file for easy launching"""
    if platform.system() != 'Windows':
        logger.info("Skipping batch file creation (not Windows)")
        return True
    
    logger.info("Creating launch_archer_minimal.bat...")
    
    bat_content = """@echo off
setlocal enabledelayedexpansion

echo ==========================================
echo ARCHER Minimal Launch Script
echo ==========================================

:: Check if Python is installed
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

:: Activate virtual environment
if exist ".venv\Scripts\activate" (
    echo Activating virtual environment...
    call .venv\Scripts\activate
) else (
    echo Virtual environment not found. Creating...
    python -m venv .venv
    call .venv\Scripts\activate
    pip install -r requirements_minimal.txt
)

:: Set environment variables
set ENABLE_VISION=false
set ENABLE_ADVANCED_VOICE=false

:: Launch ARCHER
echo Launching ARCHER with minimal configuration...
python src\main.py

endlocal
"""
    
    try:
        with open('launch_archer_minimal.bat', 'w') as f:
            f.write(bat_content)
        logger.info("✅ Created launch_archer_minimal.bat")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to create batch file: {e}")
        return False

def main():
    """Main execution function"""
    logger.info("🎯 ARCHER Launch Test Script")
    logger.info("Starting systematic dependency resolution...")
    
    # Create launch log
    with open('launch_test.log', 'w') as f:
        f.write(f"ARCHER Launch Test - {datetime.now()}\n")
        f.write("=" * 60 + "\n")
    
    # Run all steps
    results = {
        "environment_test": test_environment(),
        "virtual_env_setup": setup_virtual_environment(),
        "minimal_dependencies": install_minimal_dependencies(),
        "environment_config": configure_environment(),
        "component_tests": test_component_imports(),
        "launch_attempt": False,  # Will be set by launch_archer
        "batch_file": create_launch_bat()
    }
    
    # Only attempt launch if all previous steps succeeded
    if all(results.values()):
        results["launch_attempt"] = launch_archer()
    else:
        logger.error("❌ Skipping launch due to previous failures")
        logger.info("Please check the issues above and run again")
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("SUMMARY")
    logger.info("=" * 60)
    
    for step, success in results.items():
        status = "✅" if success else "❌"
        logger.info(f"{status} {step.replace('_', ' ').title()}")
    
    if results["launch_attempt"]:
        logger.info("\n🎉 ARCHER is now running!")
        logger.info("You can use the GUI to interact with the LLM.")
    else:
        logger.info("\n⚠️  Launch not attempted due to issues")
        logger.info("Please review the log file for details: launch_test.log")
        logger.info("Try running: launch_archer_minimal.bat")
    
    return all(results.values())

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Fatal error in launch test script: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)