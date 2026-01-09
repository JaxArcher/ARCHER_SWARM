#!/usr/bin/env python3
"""
Test script to verify service connections before launching GUI
"""

import requests
import sys

def test_services():
    """Test all required services are available"""
    print("Testing service connections...")
    
    services = [
        ("Ollama LLM", "http://localhost:11434/api/tags", "GET"),
        ("ChromaDB", "http://localhost:8001/api/v2/heartbeat", "GET"),
        ("ARCHER Backend", "http://localhost:8000/health", "GET"),
    ]
    
    all_ok = True
    
    for name, url, method in services:
        try:
            if method == "GET":
                response = requests.get(url, timeout=5)
            else:
                response = requests.post(url, timeout=5)
            
            if response.status_code < 400:
                print(f"✅ {name} - OK (Status: {response.status_code})")
            else:
                print(f"❌ {name} - Error (Status: {response.status_code})")
                all_ok = False
                
        except Exception as e:
            print(f"❌ {name} - Connection failed: {e}")
            all_ok = False
    
    return all_ok

def test_ollama_models():
    """Test if Ollama has any models loaded"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = data.get("models", [])
            if models:
                print(f"✅ Ollama has {len(models)} model(s) loaded")
                for model in models:
                    print(f"   - {model['name']}")
            else:
                print("⚠️  Ollama is running but no models are loaded")
                print("   You may need to pull a model first:")
                print('   Example: curl http://localhost:11434/api/pull -d \'{"name": "llama3"}\'')
        return True
    except Exception as e:
        print(f"❌ Could not check Ollama models: {e}")
        return False

if __name__ == "__main__":
    print("ARCHER Service Connection Test")
    print("=" * 50)
    
    services_ok = test_services()
    print()
    test_ollama_models()
    
    print("\n" + "=" * 50)
    if services_ok:
        print("🎉 All services are available!")
        print("You can now launch the GUI:")
        print("  .venv/bin/python gui_main.py")
        print("  or")
        print("  .venv/bin/python archer_desktop_gui.py")
    else:
        print("❌ Some services are not available.")
        print("Please check Docker containers and try again.")
    
    sys.exit(0 if services_ok else 1)