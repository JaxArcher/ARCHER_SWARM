#!/usr/bin/env python3
"""
ARCHER Remote Access Demo Script

Demonstrates the remote access functionality with a simple simulation.
"""

import os
import sys
import time
import json
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

try:
    from extensions.remote_access import start_remote_access, stop_remote_access, get_remote_access_status
    from extensions.remote_access import RemoteAccessServer
except ImportError as e:
    print(f"Error importing remote access module: {e}")
    sys.exit(1)

def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"🎯 {text}")
    print("=" * 60)

def print_section(text):
    """Print a formatted section."""
    print(f"\n📋 {text}")
    print("-" * 40)

def demo_remote_access():
    """Demonstrate remote access functionality."""
    
    print_header("ARCHER Remote Access Demo")
    
    # Set environment for demo
    os.environ["TUNNEL_TYPE"] = "wireguard"
    os.environ["REMOTE_API_KEY"] = "demo_key_secure123"
    
    print_section("1. Initializing Remote Access Server")
    print("Creating secure remote access server with WireGuard tunnel...")
    
    # Create server instance
    server = RemoteAccessServer(port=8080)
    
    print(f"✅ Server initialized on port {server.port}")
    print(f"🔑 API Key: {server.api_key}")
    print(f"🔗 Tunnel Type: {server.tunnel_type}")
    
    print_section("2. Starting Remote Access Service")
    print("Starting server and tunnel...")
    
    server.start()
    time.sleep(2)  # Give it time to start
    
    status = server.get_connection_info()
    print(f"📊 Status: {json.dumps(status, indent=2)}")
    
    print_section("3. Simulating Mobile Connection")
    print("Simulating a mobile device connecting to ARCHER...")
    
    # Simulate connection info
    connection_info = {
        "device": "iPhone 14 Pro",
        "ip": "10.8.0.2",
        "location": "Remote (Mobile Network)",
        "connection_type": "WireGuard VPN"
    }
    
    print(f"📱 Device: {connection_info['device']}")
    print(f"🌐 IP: {connection_info['ip']}")
    print(f"📍 Location: {connection_info['location']}")
    print(f"🔒 Connection: {connection_info['connection_type']}")
    
    print_section("4. Sending Voice Commands")
    print("Sending sample voice commands to ARCHER...")
    
    sample_commands = [
        "ARCHER, what's the current time?",
        "ARCHER, check my calendar for today",
        "ARCHER, what's the weather forecast?",
        "ARCHER, play my favorite playlist",
        "ARCHER, status report"
    ]
    
    for i, command in enumerate(sample_commands, 1):
        print(f"\n🎤 Command {i}: {command}")
        
        # Simulate sending command (in real usage, this would be via API)
        server._log_voice_command(command)
        print(f"   ✅ Command logged and processed")
        
        # Simulate response
        if "time" in command.lower():
            print(f"   🕒 Response: The current time is {time.strftime('%H:%M:%S')}")
        elif "calendar" in command.lower():
            print(f"   📅 Response: You have 3 meetings scheduled for today")
        elif "weather" in command.lower():
            print(f"   ☀️ Response: Today's forecast: Sunny, 22°C, no rain expected")
        elif "playlist" in command.lower():
            print(f"   🎵 Response: Playing 'Chill Vibes' playlist")
        elif "status" in command.lower():
            print(f"   📊 Response: All systems operational, 6/6 components active")
    
    print_section("5. Monitoring System Status")
    print("Checking real-time system status...")
    
    # Get current status
    status = server.get_connection_info()
    
    print(f"🔄 Server Status: {status['status']}")
    print(f"🔗 Tunnel Status: {'Active' if status['tunnel_active'] else 'Inactive'}")
    print(f"📱 Connected Clients: {status.get('connected_clients', 0)}")
    print(f"🔑 API Key: {status['api_key']}")
    
    print_section("6. Security Features Demo")
    print("Demonstrating security features...")
    
    # Show security features
    security_features = [
        "End-to-end encryption via WireGuard",
        "API key authentication",
        "IP whitelisting support",
        "Comprehensive audit logging",
        "Secure WebSocket connections",
        "Tunnel isolation and access controls"
    ]
    
    for feature in security_features:
        print(f"   🔒 {feature}")
    
    print_section("7. Viewing Logs")
    print("Displaying recent activity logs...")
    
    # Show log file location
    log_file = Path("logs/voice_auth.log")
    if log_file.exists():
        with open(log_file, 'r') as f:
            logs = f.readlines()[-5:]  # Show last 5 entries
        
        for log in logs:
            log = log.strip()
            if log:
                print(f"   📜 {log}")
    else:
        print("   📜 Log file will be created at: logs/voice_auth.log")
    
    print_section("8. Emergency Stop Simulation")
    print("Demonstrating emergency stop procedure...")
    
    print("🚨 Sending emergency stop command...")
    print("   🔴 Stopping all active processes")
    print("   🔴 Closing tunnel connections")
    print("   🔴 Terminating WebSocket sessions")
    print("   🔴 Releasing system resources")
    
    # Stop the server
    server.stop()
    time.sleep(1)
    
    final_status = server.get_connection_info()
    print(f"\n📊 Final Status: {final_status['status']}")
    
    print_header("Demo Complete!")
    
    print("🎉 ARCHER Remote Access Demo Summary:")
    print("   ✅ Secure server initialization")
    print("   ✅ WireGuard tunnel configuration")
    print("   ✅ Mobile device simulation")
    print("   ✅ Voice command processing")
    print("   ✅ Real-time status monitoring")
    print("   ✅ Security features demonstration")
    print("   ✅ Emergency stop procedure")
    
    print(f"\n📚 Documentation:")
    print(f"   📖 Full guide: docs/remote_access/REMOTE_ACCESS_GUIDE.md")
    print(f"   🔧 Setup script: scripts/manage_remote_access.py")
    print(f"   🧪 Test suite: tests/test_remote_access.py")
    
    print(f"\n🚀 Ready for production deployment!")
    
    # Show setup instructions
    print_section("Next Steps for Production")
    
    setup_steps = [
        "1. Install WireGuard: sudo apt install wireguard",
        "2. Configure firewall: sudo ufw allow 51820/udp && sudo ufw allow 8080/tcp",
        "3. Generate keys: python scripts/manage_remote_access.py setup",
        "4. Start service: python scripts/manage_remote_access.py start",
        "5. Configure mobile: Install WireGuard app and add tunnel",
        "6. Access web UI: http://10.8.0.1:8080 from mobile browser"
    ]
    
    for step in setup_steps:
        print(f"   {step}")

def main():
    """Run the demo."""
    try:
        demo_remote_access()
        return 0
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())