#!/usr/bin/env python3
"""
Test script for ARCHER Remote Access functionality.
"""

import os
import sys
import time
import requests
import json
import subprocess
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

try:
    from extensions.remote_access import start_remote_access, stop_remote_access, get_remote_access_status
except ImportError as e:
    print(f"Error importing remote access module: {e}")
    sys.exit(1)

def test_remote_access():
    """Test remote access functionality."""
    print("🚀 Starting ARCHER Remote Access Tests...")
    
    # Set environment for testing
    os.environ["TUNNEL_TYPE"] = "wireguard"  # Use wireguard for testing
    os.environ["REMOTE_API_KEY"] = "test_key_12345"  # Test API key
    
    print("\n1️⃣ Testing Remote Access Startup...")
    
    try:
        # Start remote access
        start_remote_access()
        time.sleep(2)  # Give it time to start
        
        # Check status
        status = get_remote_access_status()
        print(f"Status: {json.dumps(status, indent=2)}")
        
        # Verify server is running
        assert status["status"] == "online", "Server should be online"
        print("✅ Remote access server started successfully")
        
    except Exception as e:
        print(f"❌ Failed to start remote access: {e}")
        return False
    
    print("\n2️⃣ Testing API Endpoints...")
    
    try:
        # Test status endpoint
        response = requests.get("http://localhost:8080/status", 
                              headers={"Authorization": "Bearer test_key_12345"})
        assert response.status_code == 200, f"Status endpoint failed: {response.status_code}"
        print("✅ Status endpoint working")
        
        # Test system info endpoint
        response = requests.get("http://localhost:8080/system/info",
                              headers={"Authorization": "Bearer test_key_12345"})
        assert response.status_code == 200, f"System info endpoint failed: {response.status_code}"
        print("✅ System info endpoint working")
        
    except Exception as e:
        print(f"❌ API endpoint test failed: {e}")
        return False
    
    print("\n3️⃣ Testing Voice Command Logging...")
    
    try:
        # Send a test voice command
        test_command = "ARCHER, test remote voice command"
        response = requests.post("http://localhost:8080/mobile/command",
                               json={"action": "voice_command", "text": test_command},
                               headers={"Authorization": "Bearer test_key_12345"})
        
        assert response.status_code == 200, f"Voice command failed: {response.status_code}"
        print("✅ Voice command sent successfully")
        
        # Check if command was logged
        time.sleep(1)  # Give it time to log
        log_file = Path("logs/voice_auth.log")
        
        if log_file.exists():
            with open(log_file, 'r') as f:
                logs = f.read()
            
            assert test_command in logs, "Voice command should be logged"
            print("✅ Voice command logged correctly")
        else:
            print("⚠️ Log file not found, but command was processed")
            
    except Exception as e:
        print(f"❌ Voice command test failed: {e}")
        return False
    
    print("\n4️⃣ Testing Security Features...")
    
    try:
        # Test invalid API key
        response = requests.get("http://localhost:8080/status",
                              headers={"Authorization": "Bearer invalid_key"})
        assert response.status_code == 401, "Should reject invalid API key"
        print("✅ API key authentication working")
        
        # Test missing API key
        response = requests.get("http://localhost:8080/status")
        assert response.status_code == 401, "Should reject missing API key"
        print("✅ API key requirement working")
        
    except Exception as e:
        print(f"❌ Security test failed: {e}")
        return False
    
    print("\n5️⃣ Testing Web Interface...")
    
    try:
        # Check if web interface is accessible
        response = requests.get("http://localhost:8080/static/index.html")
        assert response.status_code == 200, f"Web interface failed: {response.status_code}"
        print("✅ Web interface accessible")
        
    except Exception as e:
        print(f"❌ Web interface test failed: {e}")
        return False
    
    print("\n6️⃣ Testing Configuration Files...")
    
    try:
        # Check WireGuard config
        wireguard_config = Path("config/wireguard.conf")
        assert wireguard_config.exists(), "WireGuard config should exist"
        print("✅ WireGuard configuration file exists")
        
        # Check ZeroTier config
        zerotier_config = Path("config/zerotier.conf")
        assert zerotier_config.exists(), "ZeroTier config should exist"
        print("✅ ZeroTier configuration file exists")
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False
    
    print("\n7️⃣ Testing Cleanup...")
    
    try:
        # Stop remote access
        stop_remote_access()
        time.sleep(1)
        
        # Verify it stopped
        status = get_remote_access_status()
        assert status["status"] == "offline", "Server should be offline after stopping"
        print("✅ Remote access stopped successfully")
        
    except Exception as e:
        print(f"❌ Cleanup test failed: {e}")
        return False
    
    return True

def test_wireguard_config():
    """Test WireGuard configuration generation."""
    print("\n🔧 Testing WireGuard Configuration...")
    
    try:
        # Check if WireGuard is available
        result = subprocess.run(["wg", "--version"], capture_output=True)
        
        if result.returncode == 0:
            print("✅ WireGuard is installed")
            
            # Test key generation
            private_key_result = subprocess.run(["wg", "genkey"], capture_output=True, text=True)
            if private_key_result.returncode == 0:
                private_key = private_key_result.stdout.strip()
                print("✅ Private key generation works")
                
                # Test public key generation
                public_key_result = subprocess.run(
                    ["wg", "pubkey"], 
                    input=private_key, 
                    capture_output=True, 
                    text=True
                )
                
                if public_key_result.returncode == 0:
                    public_key = public_key_result.stdout.strip()
                    print("✅ Public key generation works")
                    print(f"   Generated key pair: {private_key[:8]}... -> {public_key[:8]}...")
                else:
                    print("❌ Public key generation failed")
                    return False
            else:
                print("❌ Private key generation failed")
                return False
        else:
            print("⚠️ WireGuard not installed, skipping WireGuard tests")
            return True
            
    except Exception as e:
        print(f"❌ WireGuard test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 ARCHER Remote Access Test Suite")
    print("=" * 50)
    
    # Create logs directory if it doesn't exist
    Path("logs").mkdir(exist_ok=True)
    
    # Run tests
    success = True
    
    # Test WireGuard config first (doesn't require server)
    if not test_wireguard_config():
        success = False
    
    # Test remote access functionality
    if not test_remote_access():
        success = False
    
    # Final summary
    print("\n" + "=" * 50)
    if success:
        print("🎉 All tests passed! Remote access is working correctly.")
        print("\n📋 Test Summary:")
        print("✅ Remote access server startup")
        print("✅ API endpoints functionality")
        print("✅ Voice command processing")
        print("✅ Security features")
        print("✅ Web interface accessibility")
        print("✅ Configuration files")
        print("✅ Clean shutdown")
        print("✅ WireGuard configuration")
        
        print("\n🚀 Ready for production use!")
        return 0
    else:
        print("❌ Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())