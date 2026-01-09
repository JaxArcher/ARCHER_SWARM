#!/usr/bin/env python3
"""
Test communication between components
"""

import requests
import json
from datetime import datetime

def test_backend_communication():
    """Test backend API communication"""
    print("🔄 Testing backend communication...")
    
    try:
        # Test health endpoint
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Backend health check successful!")
            print(f"   Status: {health_data.get('status', 'unknown')}")
            print(f"   Ollama URL: {health_data.get('ollama_url', 'unknown')}")
            print(f"   LM Studio URL: {health_data.get('lmstudio_url', 'unknown')}")
            print(f"   Mem0 available: {health_data.get('mem0_available', False)}")
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
            
        # Test agent invoke endpoint
        test_messages = [
            {"role": "user", "content": "Hello, how are you today?"}
        ]
        
        response = requests.post(
            "http://localhost:8000/agent/invoke",
            json={"messages": test_messages},
            timeout=30
        )
        
        if response.status_code == 200:
            invoke_data = response.json()
            print("✅ Agent invoke successful!")
            print(f"   Response: {invoke_data.get('final_response', 'No response')[:100]}...")
            print(f"   Verification status: {invoke_data.get('verification_status', {})}")
        else:
            print(f"❌ Agent invoke failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
        return True
        
    except Exception as e:
        print(f"💥 Communication test error: {e}")
        return False

def test_ollama_communication():
    """Test direct Ollama communication"""
    print("🤖 Testing Ollama communication...")
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.1:8b",
                "prompt": "Hello, how are you?",
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Ollama communication successful!")
            print(f"   Response: {data.get('response', 'No response')[:50]}...")
        else:
            print(f"❌ Ollama communication failed: {response.status_code}")
            return False
            
        return True
        
    except Exception as e:
        print(f"💥 Ollama test error: {e}")
        return False

if __name__ == "__main__":
    print(f"🚀 Starting ARCHER communication tests at {datetime.now()}")
    print("=" * 60)
    
    backend_success = test_backend_communication()
    print()
    ollama_success = test_ollama_communication()
    
    print()
    print("=" * 60)
    if backend_success and ollama_success:
        print("🎉 All communication tests passed!")
    else:
        print("⚠️  Some communication tests failed!")
        
    print(f"⏰ Tests completed at {datetime.now()}")