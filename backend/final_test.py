#!/usr/bin/env python3
"""
Final comprehensive test for ARCHER LLM integration
"""
import sys
import os
import requests
import json
import threading
import time
from main import app
import uvicorn

def test_llm_services():
    """Test both LLM services directly"""
    print("🔍 Testing LLM Services Directly")
    print("=" * 50)
    
    # Test Ollama
    print("\n1. Testing Ollama...")
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        models = response.json().get('models', [])
        print(f"   ✅ Ollama reachable - Models: {models}")
        if not models:
            print("   ⚠️  No models loaded. Run: ollama pull llama3")
    except Exception as e:
        print(f"   ❌ Ollama not reachable: {e}")
    
    # Test LM Studio
    print("\n2. Testing LM Studio...")
    try:
        response = requests.get('http://169.254.123.237:1234/v1/models', timeout=5)
        models = response.json().get('data', [])
        print(f"   ✅ LM Studio reachable - Models: {[m['id'] for m in models]}")
    except Exception as e:
        print(f"   ❌ LM Studio not reachable: {e}")

def start_backend():
    """Start backend on port 8006"""
    uvicorn.run(app, host='0.0.0.0', port=8006)

def test_backend():
    """Test the backend integration"""
    print("\n🧪 Testing ARCHER Backend Integration")
    print("=" * 50)
    
    # Start backend in background
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    time.sleep(3)
    
    # Test basic conversation
    print("\n3. Testing basic conversation...")
    headers = {'Content-Type': 'application/json'}
    body = {
        'messages': [
            {'role': 'user', 'content': 'What is the capital of France?'}
        ]
    }
    
    try:
        response = requests.post('http://localhost:8006/agent/invoke',
                               json=body, headers=headers, timeout=30)
        data = response.json()
        
        print(f"   Status: {response.status_code}")
        print(f"   Response: {data['final_response'][:100]}...")
        
        if 'Paris' in data['final_response']:
            print("   🎉 SUCCESS! Got correct AI response!")
        elif 'having trouble' in data['final_response']:
            print("   ⚠️  Fallback message - Check LLM services")
        else:
            print("   🤖 Got AI response")
            
    except Exception as e:
        print(f"   ❌ Backend error: {e}")
    
    # Test PC control intent
    print("\n4. Testing PC control intent...")
    body['messages'] = [{'role': 'user', 'content': 'Open YouTube'}]
    
    try:
        response = requests.post('http://localhost:8006/agent/invoke',
                               json=body, headers=headers, timeout=30)
        data = response.json()
        
        if data['control_plan']:
            print("   ✅ Intent detection working!")
            print(f"   Action: {data['control_plan']['actions'][0]['kind']}")
        else:
            print("   ⚠️  No control plan detected")
            
    except Exception as e:
        print(f"   ❌ Intent test error: {e}")

def show_solutions():
    """Show solutions for common issues"""
    print("\n🔧 SOLUTIONS")
    print("=" * 50)
    
    print("\nIf Ollama has no models:")
    print("  ollama pull llama3")
    
    print("\nIf LM Studio not working:")
    print("  1. Check LM Studio is running")
    print("  2. Verify URL: http://169.254.123.237:1234/v1")
    print("  3. Try different model names")
    
    print("\nIf backend not working:")
    print("  1. Check port conflicts")
    print("  2. Verify .env configuration")
    print("  3. Restart backend after changes")

def main():
    """Run all tests"""
    print("🎯 ARCHER LLM Integration - Final Test")
    print("=" * 60)
    
    test_llm_services()
    test_backend()
    show_solutions()
    
    print("\n" + "=" * 60)
    print("✅ Test complete!")
    print("\nNext steps:")
    print("1. Load models into Ollama: ollama pull llama3")
    print("2. Verify LM Studio is running correctly")
    print("3. Test again with: python3 final_test.py")

if __name__ == "__main__":
    main()