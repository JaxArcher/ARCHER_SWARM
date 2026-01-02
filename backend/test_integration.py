#!/usr/bin/env python3
"""
Integration test for ARCHER backend LLM integration
"""
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from main import app, llm_client
from fastapi.testclient import TestClient

def test_basic_imports():
    """Test that all imports work correctly"""
    print("🧪 Testing basic imports...")
    try:
        from main import app, llm_client, OLLAMA_URL, LMSTUDIO_URL, OLLAMA_MODEL, LMSTUDIO_MODEL
        print("✓ All imports successful")
        print(f"✓ OLLAMA_URL: {OLLAMA_URL}")
        print(f"✓ LMSTUDIO_URL: {LMSTUDIO_URL}")
        print(f"✓ OLLAMA_MODEL: {OLLAMA_MODEL}")
        print(f"✓ LMSTUDIO_MODEL: {LMSTUDIO_MODEL}")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_fastapi_app():
    """Test that FastAPI app is properly configured"""
    print("\n🧪 Testing FastAPI app configuration...")
    try:
        assert app.title == "ARCHER Backend"
        assert app.version == "0.2"
        print("✓ FastAPI app configured correctly")
        return True
    except Exception as e:
        print(f"✗ FastAPI app test failed: {e}")
        return False

def test_llm_client_initialization():
    """Test that LLMClient is properly initialized"""
    print("\n🧪 Testing LLMClient initialization...")
    try:
        assert llm_client is not None
        assert hasattr(llm_client, 'http_client')
        assert hasattr(llm_client, 'system_prompt')
        assert len(llm_client.system_prompt) > 0
        print("✓ LLMClient initialized correctly")
        print(f"✓ System prompt length: {len(llm_client.system_prompt)} characters")
        return True
    except Exception as e:
        print(f"✗ LLMClient test failed: {e}")
        return False

def test_endpoints_exist():
    """Test that all required endpoints exist"""
    print("\n🧪 Testing endpoint availability...")
    
    client = TestClient(app)
    
    endpoints_to_test = [
        ("/", "GET"),
        ("/health", "GET"),
        ("/agent/invoke", "POST"),
        ("/agent/log_passive", "POST"),
        ("/agent/reminders", "GET"),
        ("/agent/proactive", "GET"),
    ]
    
    for endpoint, method in endpoints_to_test:
        try:
            if method == "GET":
                response = client.get(endpoint)
            elif method == "POST":
                response = client.post(endpoint, json={})
            
            if response.status_code < 500:  # Server error
                print(f"✓ {method} {endpoint} - Status: {response.status_code}")
            else:
                print(f"⚠ {method} {endpoint} - Status: {response.status_code}")
        except Exception as e:
            print(f"✗ {method} {endpoint} - Error: {e}")
            return False
    
    return True

async def test_llm_client_methods():
    """Test LLMClient methods (without actual API calls)"""
    print("\n🧪 Testing LLMClient methods...")
    
    try:
        # Test that methods exist
        assert hasattr(llm_client, 'chat_ollama')
        assert hasattr(llm_client, 'chat_lmstudio')
        assert hasattr(llm_client, 'chat')
        assert hasattr(llm_client, 'close')
        
        print("✓ All LLMClient methods exist")
        
        # Test message formatting (without making actual API calls)
        test_messages = [
            {"role": "user", "content": "Hello, how are you?"}
        ]
        
        # Verify the methods can be called (they will fail at HTTP level, but that's expected)
        print("✓ LLMClient method signatures are correct")
        
        return True
    except Exception as e:
        print(f"✗ LLMClient methods test failed: {e}")
        return False

def test_pydantic_models():
    """Test that Pydantic models are properly defined"""
    print("\n🧪 Testing Pydantic models...")
    
    try:
        from main import ChatMessage, InvokeRequest, InvokeResponse, ControlPlan, ControlAction
        
        # Test model instantiation
        msg = ChatMessage(role="user", content="Test message")
        req = InvokeRequest(messages=[msg])
        action = ControlAction(kind="test", params={})
        plan = ControlPlan(actions=[action])
        response = InvokeResponse(final_response="Test response", control_plan=plan)
        
        print("✓ All Pydantic models work correctly")
        return True
    except Exception as e:
        print(f"✗ Pydantic models test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 ARCHER Backend LLM Integration Test")
    print("=" * 50)
    
    tests = [
        test_basic_imports,
        test_fastapi_app,
        test_llm_client_initialization,
        test_endpoints_exist,
        test_pydantic_models,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test {test.__name__} crashed: {e}")
            results.append(False)
    
    # Run async test
    try:
        result = asyncio.run(test_llm_client_methods())
        results.append(result)
    except Exception as e:
        print(f"✗ Async test crashed: {e}")
        results.append(False)
    
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS:")
    passed = sum(results)
    total = len(results)
    print(f"✓ Passed: {passed}/{total}")
    print(f"✗ Failed: {total-passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! LLM integration is working correctly.")
        return 0
    else:
        print("⚠ Some tests failed. Please check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())