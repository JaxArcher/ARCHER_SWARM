#!/usr/bin/env python3
"""
ARCHER LLM Connection Fix
Diagnoses and resolves Ollama 422 errors and connection issues
"""

import os
import sys
import asyncio
import aiohttp
import json
import logging

# Add src to path
sys.path.insert(0, 'src')

from src.llm.connectors.ollama_connector import OllamaConnector

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def check_ollama_connection():
    """Test Ollama server connection"""
    print("=" * 60)
    print("OLLAMA CONNECTION TEST")
    print("=" * 60)
    
    try:
        # Test basic connection
        url = "http://localhost:11434/api/tags"
        
        # Try synchronous request first
        import requests
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            models = [m["name"] for m in data.get("models", [])]
            print(f"✅ Ollama server connected")
            print(f"Available models: {models if models else 'None'}")
            return models
        else:
            print(f"❌ Ollama connection failed: {response.status_code}")
            print(f"Response: {response.text}")
            return []
            
    except Exception as e:
        print(f"❌ Ollama connection error: {e}")
        return []

async def test_ollama_generation():
    """Test actual generation with error handling"""
    print("=" * 60)
    print("OLLAMA GENERATION TEST")
    print("=" * 60)
    
    try:
        # Create connector
        connector = OllamaConnector(base_url="http://localhost:11434")
        
        # Check available models
        models = await connector._ensure_model_loaded("llama3.1:8b")
        
        if not models:
            print("❌ No models available in Ollama")
            print("Try pulling a model first:")
            print("  curl http://localhost:11434/api/pull -d '{"name": "llama3.1:8b"}'")
            return False
        
        # Test simple generation
        print("Testing generation...")
        result = await connector.generate(
            prompt="Hello, how are you?",
            model="llama3.1:8b"
        )
        
        print(f"✅ Generation successful!")
        print(f"Response: {result['response'][:100]}...")
        print(f"Tokens: {result['tokens']}")
        print(f"Latency: {result['latency']:.2f}s")
        
        await connector.close()
        return True
        
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        
        # Handle specific errors
        if "422" in str(e):
            print("\n🔍 422 Error Analysis:")
            print("This typically means:")
            print("1. Model not loaded in Ollama")
            print("2. Invalid API payload format")
            print("3. Ollama API version mismatch")
            
            print("\n🔧 Try these fixes:")
            print("1. Pull a model: curl http://localhost:11434/api/pull -d '{"name": "llama3"}'")
            print("2. Check Ollama logs: docker logs ollama_server")
            print("3. Test API directly: curl http://localhost:11434/api/generate -d '{"model": "llama3", "prompt": "hi"}'")
        
        return False

async def pull_ollama_model(model_name="llama3"):
    """Pull a model into Ollama"""
    print("=" * 60)
    print(f"PULLING MODEL: {model_name}")
    print("=" * 60)
    
    try:
        url = "http://localhost:11434/api/pull"
        payload = {"name": model_name}
        
        # This may take a while
        import requests
        response = requests.post(url, json=payload, stream=True)
        
        if response.status_code == 200:
            print(f"✅ Model pull started: {model_name}")
            print("This may take several minutes...")
            
            # Show progress
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    print(".", end="", flush=True)
            
            print("\n✅ Model pull complete!")
            return True
        else:
            print(f"❌ Model pull failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Model pull error: {e}")
        return False

async def main():
    """Main troubleshooting routine"""
    print("🤖 ARCHER LLM Connection Fix")
    print("=" * 60)
    
    # Step 1: Check connection
    models = check_ollama_connection()
    print()
    
    # Step 2: If no models, pull one
    if not models:
        print("No models found. Pulling llama3...")
        await pull_ollama_model("llama3")
        print()
        
        # Recheck connection
        models = check_ollama_connection()
        print()
    
    # Step 3: Test generation
    if models:
        success = await test_ollama_generation()
        print()
        
        if success:
            print("🎉 LLM connection is working!")
            print("Try launching ARCHER again:")
            print("  python gui_main.py")
        else:
            print("⚠️  LLM connection issues remain")
            print("Check the specific error messages above")
    else:
        print("❌ Could not establish LLM connection")
        print("Manual troubleshooting needed")
    
    print()
    print("Additional troubleshooting:")
    print("1. Check Ollama container: docker ps | grep ollama")
    print("2. View Ollama logs: docker logs ollama_server")
    print("3. Test Ollama API: curl http://localhost:11434/api/tags")
    print("4. Check model list: python -c \"import requests; print(requests.get('http://localhost:11434/api/tags').json())\"")

if __name__ == "__main__":
    asyncio.run(main())