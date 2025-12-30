# ARCHER Remote Access Guide

## 🚀 Overview

ARCHER's remote access feature allows you to securely connect to and control your ARCHER system from anywhere using your smartphone, tablet, or laptop. This guide covers setup, configuration, and usage of the secure remote access system.

## 🔒 Security Architecture

ARCHER uses a **defense-in-depth** approach for remote access:

1. **Secure Tunnels**: WireGuard or ZeroTier VPN for encrypted communication
2. **API Authentication**: JWT/API key authentication for all requests
3. **IP Whitelisting**: Optional network-based access control
4. **End-to-End Encryption**: All data encrypted in transit
5. **Audit Logging**: Comprehensive logging of all remote actions

## 📋 Requirements

### Hardware
- ARCHER server with internet connection
- Mobile device (iOS/Android) or remote computer
- Stable internet connection on both ends

### Software
- **Server Side:**
  - WireGuard or ZeroTier installed
  - Python 3.10+
  - FastAPI and Uvicorn
  - Firewall configured

- **Client Side:**
  - WireGuard or ZeroTier app
  - Modern web browser (Chrome, Safari, Firefox)
  - Internet connection

## 🔧 Installation

### Step 1: Install Dependencies

```bash
# Install system dependencies
sudo apt update
sudo apt install -y wireguard ufw

# Install Python dependencies
pip install fastapi uvicorn

# Install ZeroTier (optional)
curl -s https://install.zerotier.com | sudo bash
```

### Step 2: Setup Remote Access

```bash
# Run setup script
python scripts/manage_remote_access.py setup --tunnel wireguard

# Or for ZeroTier
python scripts/manage_remote_access.py setup --tunnel zerotier
```

### Step 3: Configure Firewall

```bash
# Allow WireGuard port
sudo ufw allow 51820/udp

# Allow API port
sudo ufw allow 8080/tcp

# Enable firewall
sudo ufw enable
```

## 🌐 WireGuard Setup

### Server Configuration

1. **Generate Keys** (automatic during setup):
   ```bash
   wg genkey | tee privatekey | wg pubkey > publickey
   ```

2. **Edit Configuration**:
   ```bash
   nano config/wireguard.conf
   ```

3. **Example Configuration**:
   ```ini
   [Interface]
   PrivateKey = YOUR_SERVER_PRIVATE_KEY
   Address = 10.8.0.1/24
   ListenPort = 51820
   DNS = 8.8.8.8, 8.8.4.4
   
   PostUp = iptables -A FORWARD -i %i -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
   PostDown = iptables -D FORWARD -i %i -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE
   
   [Peer]
   PublicKey = CLIENT_PUBLIC_KEY
   AllowedIPs = 10.8.0.2/32
   ```

### Mobile Client Configuration

1. **Install WireGuard App**:
   - iOS: App Store - "WireGuard"
   - Android: Play Store - "WireGuard"

2. **Create New Tunnel**:
   - Name: "ARCHER Remote"
   - Public Key: Your client's public key
   - Address: `10.8.0.2/32`
   - DNS: `8.8.8.8, 8.8.4.4`

3. **Add Peer**:
   - Public Key: Server's public key (from setup)
   - Endpoint: `your-server-ip:51820`
   - Allowed IPs: `10.8.0.0/24`
   - Persistent Keepalive: `25`

4. **Connect**: Activate the tunnel

## 🔗 ZeroTier Setup

### Server Configuration

1. **Join Network**:
   ```bash
   sudo zerotier-cli join NETWORK_ID
   ```

2. **Authorize in ZeroTier Central**:
   - Go to https://my.zerotier.com/
   - Find your server and authorize it

3. **Configure Network**:
   ```bash
   nano config/zerotier.conf
   ```

### Mobile Client Configuration

1. **Install ZeroTier App**:
   - iOS: App Store - "ZeroTier One"
   - Android: Play Store - "ZeroTier One"

2. **Join Network**:
   - Open app and join the same network ID
   - Authorize device in ZeroTier Central

3. **Connect**: The app will automatically connect

## 🚀 Starting Remote Access

### Start the Server

```bash
# Start remote access service
python scripts/manage_remote_access.py start --tunnel wireguard

# Or for ZeroTier
python scripts/manage_remote_access.py start --tunnel zerotier
```

### Check Status

```bash
# Check service status
python scripts/manage_remote_access.py status
```

### Stop the Server

```bash
# Stop remote access service
python scripts/manage_remote_access.py stop
```

## 📱 Mobile Access

### Access the Web Interface

1. **Connect to Tunnel**: Ensure your mobile device is connected via WireGuard/ZeroTier
2. **Open Browser**: Navigate to `http://10.8.0.1:8080` (WireGuard) or your ZeroTier IP
3. **Enter API Key**: Use the API key displayed during setup

### Web Interface Features

- **System Status**: Monitor ARCHER's health and connectivity
- **Voice Commands**: Send voice commands remotely
- **Logs**: View recent activity and voice commands
- **Setup Guide**: Step-by-step connection instructions
- **Emergency Stop**: Immediate system halt

## 🎤 Using Voice Commands Remotely

### Send Voice Commands

1. **Type Command**: Enter text in the voice command input
2. **Send**: Click "Send Command" or press Enter
3. **Confirmation**: Receive confirmation of command execution

### Example Commands

```
"ARCHER, what's the current time?"
"ARCHER, check my calendar for today"
"ARCHER, what's the weather forecast?"
"ARCHER, play my favorite playlist"
"ARCHER, status report"
```

## 📊 Monitoring and Logging

### View Logs

```bash
# View remote access logs
tail -f logs/remote_access.log

# View security logs
tail -f logs/remote_access_security.log

# View voice command logs
tail -f logs/voice_auth.log
```

### Log Files

- `logs/remote_access.log`: Server operation logs
- `logs/remote_access_security.log`: Security events and authentication
- `logs/voice_auth.log`: Voice commands (including remote)
- `logs/remote_access_manager.log`: Management script logs

## 🛡️ Security Best Practices

### API Key Management

- **Rotate Regularly**: Change API keys periodically
- **Keep Secure**: Never share API keys in plain text
- **Use Environment Variables**: Store keys in `.env` files

### Network Security

- **Use Strong Passwords**: For WireGuard keys
- **Enable Firewall**: Configure UFW or similar
- **Monitor Connections**: Check active clients regularly
- **Update Software**: Keep WireGuard/ZeroTier updated

### Access Control

- **IP Whitelisting**: Configure `ALLOWED_NETWORKS` in `.env`
- **Limit Exposure**: Only expose necessary ports
- **Use VPN**: Always connect through the secure tunnel

## 🔄 Troubleshooting

### Common Issues

#### Tunnel Connection Failed

- **Check**: `sudo wg show` or `zerotier-cli status`
- **Solution**: Restart tunnel service
- **Logs**: `journalctl -u wg-quick@wg0`

#### API Not Responding

- **Check**: `curl http://localhost:8080/status`
- **Solution**: Restart remote access service
- **Logs**: `tail -f logs/remote_access.log`

#### Authentication Failed

- **Check**: API key in configuration
- **Solution**: Regenerate API key
- **Command**: `python scripts/manage_remote_access.py setup`

#### Mobile Can't Connect

- **Check**: Tunnel connection on mobile
- **Solution**: Reinstall tunnel app
- **Verify**: IP address and port configuration

## 📖 API Documentation

### Endpoints

#### GET `/status`
- **Description**: Get system status
- **Authentication**: Required
- **Response**: `{"status": "online", "tunnel": "wireguard", "tunnel_active": true}`

#### POST `/command`
- **Description**: Execute remote command
- **Authentication**: Required
- **Body**: `{"action": "command_name", "params": {}}`
- **Response**: `{"result": "Command received", "command_id": "abc123"}`

#### GET `/logs`
- **Description**: Get recent logs
- **Authentication**: Required
- **Query**: `?limit=50`
- **Response**: `{"logs": ["log entry 1", "log entry 2"], "count": 2}`

#### POST `/mobile/command`
- **Description**: Mobile-optimized command
- **Authentication**: Required
- **Body**: `{"action": "voice_command", "text": "your command"}`
- **Response**: `{"status": "voice_command_received"}`

#### WebSocket `/ws`
- **Description**: Real-time updates
- **Authentication**: Via API key in initial connection
- **Messages**: Command execution notifications

## 🎯 Advanced Configuration

### Custom Ports

```bash
# Set custom port
export REMOTE_API_PORT=8443
python scripts/manage_remote_access.py start
```

### IP Whitelisting

```bash
# Allow specific networks
export ALLOWED_NETWORKS="192.168.1.0,10.0.0.0"
python scripts/manage_remote_access.py start
```

### Custom API Keys

```bash
# Set custom API key
export REMOTE_API_KEY="your_secure_key_here"
python scripts/manage_remote_access.py start
```

## 📱 Mobile App Development

### API Integration

```javascript
// JavaScript example for mobile app
const API_KEY = 'your_api_key';
const BASE_URL = 'http://10.8.0.1:8080';

async function sendVoiceCommand(text) {
    const response = await fetch(`${BASE_URL}/mobile/command`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${API_KEY}`
        },
        body: JSON.stringify({
            action: 'voice_command',
            text: text
        })
    });
    
    return await response.json();
}
```

### WebSocket Integration

```javascript
// WebSocket example
const socket = new WebSocket('ws://10.8.0.1:8080/ws');

socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
    
    if (data.type === 'command_execution') {
        // Handle command execution update
    }
};

socket.onerror = (error) => {
    console.error('WebSocket error:', error);
};
```

## 🔒 Emergency Procedures

### Emergency Stop

```bash
# Send emergency stop command
python scripts/manage_remote_access.py stop

# Or via API
curl -X POST http://localhost:8080/mobile/command \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"action": "emergency_stop"}'
```

### Manual Tunnel Shutdown

```bash
# Stop WireGuard
sudo wg-quick down wg0

# Leave ZeroTier network
sudo zerotier-cli leave NETWORK_ID
```

## 📚 Additional Resources

- [WireGuard Documentation](https://www.wireguard.com/)
- [ZeroTier Documentation](https://www.zerotier.com/manual/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [ARCHER Security Guide](SECURITY_GUIDE.md)

## 🆘 Support

If you encounter issues:

1. **Check Logs**: Review `logs/remote_access*.log` files
2. **Verify Connection**: Ensure tunnel is active on both ends
3. **Test Locally**: Try accessing API from server first
4. **Check Firewall**: Verify ports are open
5. **Review Configuration**: Double-check config files

For persistent issues, consult the ARCHER development team or open an issue in the project repository.

---

**ARCHER Remote Access © 2025** | Secure | Reliable | Private