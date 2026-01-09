#!/usr/bin/env python3
"""
Test Chatterbox TTS Integration
Tests the connection between TTS manager and Chatterbox Docker service
"""

import sys
import os
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

def test_chatterbox_connection():
    """Test direct connection to Chatterbox service"""
    print("🔍 Testing Chatterbox TTS connection...")
    
    try:
        import requests
        
        # Test health endpoint
        health_url = "http://localhost:5501/health"
        print(f"Testing health endpoint: {health_url}")
        
        response = requests.get(health_url, timeout=10)
        
        if response.status_code == 200:
            print("✅ Chatterbox health check passed!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def test_tts_manager():
    """Test TTS manager with Chatterbox engine"""
    print("\n🎤 Testing TTS Manager...")
    
    try:
        from src.voice.tts import get_tts_manager
        
        manager = get_tts_manager()
        info = manager.get_engine_info()
        
        print(f"Current engine: {info['current_engine']}")
        print(f"Available engines: {info['available_engines']}")
        print(f"Chatterbox available: {info['chatterbox_tts_available']}")
        
        if info['current_engine'] == 'chatterbox' and info['chatterbox_tts_available']:
            print("✅ TTS Manager configured correctly!")
            return True
        else:
            print("❌ TTS Manager configuration issue")
            return False
            
    except Exception as e:
        print(f"❌ TTS Manager test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tts_generation():
    """Test actual TTS generation"""
    print("\n🎵 Testing TTS generation...")
    
    try:
        from src.voice.tts import get_tts_manager
        
        manager = get_tts_manager()
        
        # Test with a simple message
        test_text = "Hello from ARCHER Chatterbox TTS integration test"
        print(f"Generating: '{test_text}'")
        
        # This will attempt to connect to Chatterbox service
        success = manager.speak(test_text)
        
        if success:
            print("✅ TTS generation successful!")
            return True
        else:
            print("❌ TTS generation failed")
            return False
            
    except Exception as e:
        print(f"❌ TTS generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🚀 ARCHER Chatterbox Integration Test")
    print("=" * 50)
    
    # Wait a moment for services to be ready
    print("Waiting for services to initialize...")
    time.sleep(5)
    
    results = []
    
    # Test 1: Direct connection
    results.append(test_chatterbox_connection())
    
    # Test 2: TTS Manager
    results.append(test_tts_manager())
    
    # Test 3: TTS Generation
    results.append(test_tts_generation())
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print(f"Connection Test: {'✅ PASS' if results[0] else '❌ FAIL'}")
    print(f"Manager Test: {'✅ PASS' if results[1] else '❌ FAIL'}")
    print(f"Generation Test: {'✅ PASS' if results[2] else '❌ FAIL'}")
    
    if all(results):
        print("\n🎉 All tests passed! Chatterbox integration working!")
        return 0
    else:
        print(f"\n⚠️  {results.count(False)} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())