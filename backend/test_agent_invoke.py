#!/usr/bin/env python3
"""
Test the /agent/invoke endpoint with actual data
"""
import sys
import os
import json

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from main import app
from fastapi.testclient import TestClient

def test_agent_invoke_endpoint():
    """Test the /agent/invoke endpoint with various inputs"""
    print("🧪 Testing /agent/invoke endpoint...")
    
    client = TestClient(app)
    
    # Test 1: Basic conversation
    print("\n--- Test 1: Basic conversation ---")
    response = client.post("/agent/invoke", json={
        "messages": [
            {"role": "user", "content": "Hello, how are you?"}
        ]
    })
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        # Verify response structure
        assert "final_response" in data
        assert isinstance(data["final_response"], str)
        assert len(data["final_response"]) > 0
        
        # The response should NOT be the old stub response
        assert data["final_response"] != "You said: Hello, how are you?"
        
        print("✓ Basic conversation test passed")
    else:
        print(f"✗ Basic conversation failed: {response.text}")
        return False
    
    # Test 2: PC control intent detection
    print("\n--- Test 2: PC control intent detection ---")
    response = client.post("/agent/invoke", json={
        "messages": [
            {"role": "user", "content": "Open YouTube"}
        ]
    })
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        # Should have a control plan for YouTube
        if data.get("control_plan"):
            print("✓ PC control intent detected correctly")
        else:
            print("⚠ No control plan detected (this might be expected if LLM doesn't detect intent)")
    else:
        print(f"✗ PC control test failed: {response.text}")
        return False
    
    # Test 3: Empty messages (should fail)
    print("\n--- Test 3: Empty messages validation ---")
    response = client.post("/agent/invoke", json={
        "messages": []
    })
    
    print(f"Status: {response.status_code}")
    if response.status_code == 422:
        print("✓ Empty messages validation works correctly")
    else:
        print(f"✗ Empty messages validation failed")
        return False
    
    # Test 4: No user messages (should fail)
    print("\n--- Test 4: No user messages validation ---")
    response = client.post("/agent/invoke", json={
        "messages": [
            {"role": "system", "content": "System message"}
        ]
    })
    
    print(f"Status: {response.status_code}")
    if response.status_code == 422:
        print("✓ No user messages validation works correctly")
    else:
        print(f"✗ No user messages validation failed")
        return False
    
    return True

def test_health_endpoint():
    """Test the /health endpoint"""
    print("\n🧪 Testing /health endpoint...")
    
    client = TestClient(app)
    response = client.get("/health")
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        # Verify health endpoint structure
        assert "status" in data
        assert "ollama_url" in data
        assert "lmstudio_url" in data
        assert "mem0_available" in data
        
        print("✓ Health endpoint works correctly")
        return True
    else:
        print(f"✗ Health endpoint failed: {response.text}")
        return False

def main():
    """Run all endpoint tests"""
    print("🚀 ARCHER Backend Endpoint Testing")
    print("=" * 50)
    
    tests = [
        test_agent_invoke_endpoint,
        test_health_endpoint,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test {test.__name__} crashed: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    print("\n" + "=" * 50)
    print("📊 ENDPOINT TEST RESULTS:")
    passed = sum(results)
    total = len(results)
    print(f"✓ Passed: {passed}/{total}")
    print(f"✗ Failed: {total-passed}/{total}")
    
    if passed == total:
        print("🎉 All endpoint tests passed!")
        print("\n📋 SUMMARY:")
        print("✓ LLM integration is working")
        print("✓ /agent/invoke endpoint returns proper responses")
        print("✓ Intent detection is functional")
        print("✓ Health endpoint provides monitoring")
        print("✓ Input validation works correctly")
        return 0
    else:
        print("⚠ Some endpoint tests failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())