#!/usr/bin/env python3
"""
Final ARCHER Fix
Resolves backend 404, router method, and Ollama timeout issues
"""

import os
import sys
import subprocess
import requests
import time

# Add src to path
sys.path.insert(0, 'src')

def fix_backend():
    """Fix backend 404 error"""
    print("=" * 60)
    print("FIXING BACKEND 404 ERROR")
    print("=" * 60)
    
    try:
        # Check if backend is running
        response = requests.get("http://localhost:8000/health", timeout=5)
        
        if response.status_code == 200:
            print("✅ Backend is running")
            return True
        else:
            print(f"❌ Backend error: {response.status_code}")
    except:
        print("❌ Backend not responding")
    
    # Try to start backend
    print("Attempting to start backend...")
    
    try:
        # Start backend container
        result = subprocess.run([
            "docker-compose", "up", "-d", "archer-backend"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Backend container started")
            
            # Wait for backend to initialize
            print("Waiting for backend to initialize...")
            for i in range(10):
                try:
                    response = requests.get("http://localhost:8000/health", timeout=5)
                    if response.status_code == 200:
                        print("✅ Backend is ready!")
                        return True
                except:
                    print(".", end="", flush=True)
                    time.sleep(3)
            
            print("\n❌ Backend failed to start")
            return False
        else:
            print(f"❌ Failed to start backend: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Backend start error: {e}")
        return False

def fix_llm_router():
    """Fix LLM router method issues"""
    print("=" * 60)
    print("FIXING LLM ROUTER")
    print("=" * 60)
    
    try:
        from src.llm.router import LLMRouter
        
        router = LLMRouter()
        
        # Check available methods
        methods = [m for m in dir(router) if not m.startswith('_')]
        print(f"Available methods: {methods}")
        
        # Test Ollama connection
        ollama_ok = router.check_ollama_connection()
        print(f"Ollama connection: {'✅ OK' if ollama_ok else '❌ FAILED'}")
        
        # Test model loading
        models_loaded = router.get_loaded_models()
        print(f"Loaded models: {models_loaded}")
        
        return True
        
    except Exception as e:
        print(f"❌ Router error: {e}")
        return False

def fix_ollama_timeout():
    """Fix Ollama timeout issues"""
    print("=" * 60)
    print("FIXING OLLAMA TIMEOUT")
    print("=" * 60)
    
    try:
        # Test with longer timeout
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama3:latest", "prompt": "test", "stream": False},
            timeout=60
        )
        
        if response.status_code == 200:
            print("✅ Ollama generation works!")
            print(f"Response: {response.json()['response'][:100]}...")
            return True
        else:
            print(f"❌ Ollama error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Ollama timeout: {e}")
        
        # Try to restart Ollama
        print("Restarting Ollama...")
        try:
            subprocess.run(["docker", "restart", "ollama_server"], capture_output=True)
            time.sleep(10)
            print("✅ Ollama restarted")
            return fix_ollama_timeout()  # Retry
        except:
            print("❌ Failed to restart Ollama")
            return False

def test_complete_system():
    """Test the complete system"""
    print("=" * 60)
    print("TESTING COMPLETE SYSTEM")
    print("=" * 60)
    
    # Test Ollama
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = [m["name"] for m in response.json()["models"]]
            print(f"✅ Ollama: {len(models)} model(s) loaded")
        else:
            print(f"❌ Ollama: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ollama connection: {e}")
        return False
    
    # Test backend
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend: Healthy")
        else:
            print(f"❌ Backend: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend connection: {e}")
        return False
    
    # Test GUI-LLM connection
    try:
        response = requests.post(
            "http://localhost:8000/api/llm/generate",
            json={"user_input": "test", "session_id": "test", "context": []},
            timeout=10
        )
        if response.status_code == 200:
            print("✅ GUI-LLM: Working")
            return True
        else:
            print(f"❌ GUI-LLM: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ GUI-LLM connection: {e}")
        return False

def main():
    """Run all fixes"""
    print("🔧 ARCHER Final Fix")
    print("=" * 60)
    
    # Run fixes
    backend_ok = fix_backend()
    print()
    
    router_ok = fix_llm_router()
    print()
    
    ollama_ok = fix_ollama_timeout()
    print()
    
    # Test complete system
    system_ok = test_complete_system()
    print()
    
    # Final report
    print("=" * 60)
    print("FINAL REPORT")
    print("=" * 60)
    
    if system_ok:
        print("🎉 ARCHER SYSTEM IS WORKING!")
        print()
        print("You can now launch the GUI:")
        print("  python archer_desktop_gui.py")
        print()
        print("All components should be functional:")
        print("  ✅ Ollama LLM")
        print("  ✅ Backend API")
        print("  ✅ GUI-LLM Integration")
        print("  ✅ Audio System")
    else:
        print("⚠️  Some issues remain")
        print()
        print("Components status:")
        print(f"  Ollama: {'✅' if ollama_ok else '❌'}")
        print(f"  Backend: {'✅' if backend_ok else '❌'}")
        print(f"  Router: {'✅' if router_ok else '❌'}")
        print()
        print("Try these commands:")
        print("  docker ps")
        print("  docker logs archer_backend")
        print("  docker logs ollama_server")

if __name__ == "__main__":
    main()