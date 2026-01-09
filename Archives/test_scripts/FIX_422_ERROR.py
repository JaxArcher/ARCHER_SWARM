#!/usr/bin/env python3
"""
ARCHER 422 Error Fix
Diagnoses and resolves the 422 error when prompting LLM from GUI
"""

import os
import sys
import asyncio
import json
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, 'src')

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def check_ollama_status():
    """Check Ollama server and models"""
    print("=" * 60)
    print("OLLAMA STATUS CHECK")
    print("=" * 60)
    
    try:
        import requests
        
        # Check server status
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            models = [m["name"] for m in data.get("models", [])]
            
            print(f"✅ Ollama server: ONLINE")
            print(f"Available models: {models if models else 'NONE'}")
            
            if not models:
                print("\n❌ NO MODELS LOADED")
                print("This is causing the 422 error!")
                print("Solution: Load a model first")
                return False, models
            else:
                print(f"✅ Models loaded: {len(models)}")
                return True, models
        else:
            print(f"❌ Ollama error: {response.status_code}")
            print(f"Response: {response.text}")
            return False, []
            
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False, []

def test_gui_llm_connection():
    """Test the GUI-LLM connection directly"""
    print("=" * 60)
    print("GUI-LLM CONNECTION TEST")
    print("=" * 60)
    
    try:
        # Test the exact same endpoint the GUI uses
        import requests
        
        # This mimics what the GUI sends
        test_payload = {
            "user_input": "Hello, test message",
            "session_id": "test_session",
            "context": []
        }
        
        # Test backend endpoint
        response = requests.post(
            "http://localhost:8000/api/llm/generate",
            json=test_payload,
            timeout=10
        )
        
        print(f"Backend response: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend connection works!")
            print(f"Response: {data.get('response', 'No response')[:100]}...")
            return True
        elif response.status_code == 422:
            print(f"❌ 422 Error from backend!")
            print(f"Error details: {response.text}")
            return False
        else:
            print(f"❌ Backend error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Backend connection failed: {e}")
        return False

def check_llm_router_config():
    """Check LLM router configuration"""
    print("=" * 60)
    print("LLM ROUTER CONFIGURATION")
    print("=" * 60)
    
    try:
        from src.llm.router import LLMRouter
        
        # Create router instance
        router = LLMRouter()
        
        print(f"✅ LLMRouter initialized")
        print(f"Available backends: {router.get_available_backends()}")
        print(f"Default model: {router.default_model}")
        
        # Check Ollama connector
        ollama_ready = router.check_ollama_connection()
        print(f"Ollama connection: {'✅ READY' if ollama_ready else '❌ NOT READY'}")
        
        return ollama_ready
        
    except Exception as e:
        print(f"❌ LLM Router error: {e}")
        return False

def fix_422_error(models):
    """Apply fixes for 422 error"""
    print("=" * 60)
    print("422 ERROR FIXES")
    print("=" * 60)
    
    fixes_applied = []
    
    # Fix 1: Ensure a model is loaded
    if not models:
        print("🔧 Fix 1: Loading default model (llama3)")
        try:
            import subprocess
            result = subprocess.run([
                "curl", "-X", "POST", 
                "http://localhost:11434/api/pull",
                "-d", '{"name": "llama3"}',
                "-H", "Content-Type: application/json"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Model pull request sent")
                fixes_applied.append("Initiated model loading")
            else:
                print(f"❌ Model pull failed: {result.stderr}")
        except Exception as e:
            print(f"❌ Could not load model: {e}")
    else:
        print(f"✅ Model already loaded: {models[0]}")
    
    # Fix 2: Check backend configuration
    print("🔧 Fix 2: Checking backend configuration")
    try:
        # Check if backend is using correct Ollama URL
        from src.llm.router import LLMRouter
        router = LLMRouter()
        
        # Set explicit Ollama URL
        os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"
        fixes_applied.append("Set Ollama base URL")
        print("✅ Ollama URL configured")
        
    except Exception as e:
        print(f"❌ Backend config error: {e}")
    
    # Fix 3: Test direct Ollama API
    print("🔧 Fix 3: Testing direct Ollama API")
    try:
        import requests
        
        # Test with first available model
        if models:
            test_payload = {
                "model": models[0],
                "prompt": "Test message",
                "stream": False
            }
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json=test_payload,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ Direct Ollama API works!")
                fixes_applied.append("Ollama API verified")
            else:
                print(f"❌ Ollama API error: {response.status_code}")
                print(f"Response: {response.text}")
        else:
            print("⚪ Skipping - no models available")
            
    except Exception as e:
        print(f"❌ Direct API test failed: {e}")
    
    return fixes_applied

def main():
    """Main troubleshooting routine"""
    print("🔧 ARCHER 422 Error Fix")
    print("=" * 60)
    print("Diagnosing the 422 error when prompting LLM from GUI")
    print()
    
    # Step 1: Check Ollama status
    models_loaded, models = check_ollama_status()
    print()
    
    # Step 2: Test GUI-LLM connection
    gui_connection_ok = test_gui_llm_connection()
    print()
    
    # Step 3: Check LLM router
    router_ok = check_llm_router_config()
    print()
    
    # Step 4: Apply fixes
    if not models_loaded or not gui_connection_ok or not router_ok:
        fixes = fix_422_error(models)
        print()
        print("Fixes applied:")
        for fix in fixes:
            print(f"  ✅ {fix}")
        print()
    
    # Final analysis
    print("=" * 60)
    print("422 ERROR ANALYSIS")
    print("=" * 60)
    
    if not models_loaded:
        print("🔍 ROOT CAUSE: No models loaded in Ollama")
        print("   The 422 error occurs because the GUI tries to use a model that doesn't exist")
        print()
        print("🎯 SOLUTION:")
        print("   1. Wait for model download to complete")
        print("   2. Verify with: curl http://localhost:11434/api/tags")
        print("   3. Restart ARCHER GUI")
    elif not gui_connection_ok:
        print("🔍 ROOT CAUSE: GUI-Backend communication issue")
        print("   The backend is rejecting the GUI's request format")
        print()
        print("🎯 SOLUTION:")
        print("   1. Check backend logs")
        print("   2. Verify backend is running: docker ps")
        print("   3. Test backend directly with correct payload format")
    elif not router_ok:
        print("🔍 ROOT CAUSE: LLM Router configuration issue")
        print("   The router can't connect to Ollama properly")
        print()
        print("🎯 SOLUTION:")
        print("   1. Check Ollama URL configuration")
        print("   2. Verify network connectivity")
        print("   3. Restart Ollama container")
    else:
        print("✅ All components appear to be working!")
        print("   The 422 error might be intermittent or already resolved")
    
    print()
    print("Additional troubleshooting:")
    print("1. Check Ollama logs: docker logs ollama_server")
    print('2. Test Ollama directly: curl http://localhost:11434/api/generate -d \'{"model": "llama3", "prompt": "test"}\'')
    print("3. Check backend logs: docker logs archer_backend")
    print("4. Verify model list: curl http://localhost:11434/api/tags")
    print("5. Restart all services: docker restart ollama_server archer_backend")

if __name__ == "__main__":
    main()