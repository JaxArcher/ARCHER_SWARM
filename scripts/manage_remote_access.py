#!/usr/bin/env python3
"""
ARCHER Remote Access Management Script

Manage WireGuard/ZeroTier tunnels and remote access server.
"""

import os
import sys
import subprocess
import argparse
import logging
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

try:
    from extensions.remote_access import start_remote_access, stop_remote_access, get_remote_access_status
except ImportError as e:
    print(f"Error importing remote access module: {e}")
    sys.exit(1)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/remote_access_manager.log')
    ]
)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if required dependencies are installed."""
    missing = []
    
    # Check WireGuard
    try:
        subprocess.run(["wg", "--version"], capture_output=True, check=True)
    except:
        missing.append("wireguard")
    
    # Check ZeroTier
    try:
        subprocess.run(["zerotier-cli", "version"], capture_output=True, check=True)
    except:
        missing.append("zerotier")
    
    # Check Python packages
    try:
        import fastapi
        import uvicorn
    except ImportError:
        missing.append("python packages (fastapi, uvicorn)")
    
    return missing

def install_wireguard():
    """Install WireGuard on Linux."""
    try:
        logger.info("Installing WireGuard...")
        subprocess.run(["sudo", "apt", "update"], check=True)
        subprocess.run(["sudo", "apt", "install", "-y", "wireguard"], check=True)
        logger.info("WireGuard installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install WireGuard: {e}")
        return False

def install_zerotier():
    """Install ZeroTier."""
    try:
        logger.info("Installing ZeroTier...")
        # ZeroTier installation method
        subprocess.run(["curl -s https://install.zerotier.com | sudo bash"], 
                      shell=True, check=True)
        logger.info("ZeroTier installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install ZeroTier: {e}")
        return False

def install_python_packages():
    """Install required Python packages."""
    try:
        logger.info("Installing Python packages...")
        subprocess.run([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn"], 
                      check=True)
        logger.info("Python packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install Python packages: {e}")
        return False

def generate_wireguard_keys():
    """Generate WireGuard keys and update config."""
    try:
        config_file = Path("config/wireguard.conf")
        
        if not config_file.exists():
            logger.error("WireGuard config file not found")
            return False
        
        # Generate server keys
        private_key_result = subprocess.run(["wg", "genkey"], capture_output=True, text=True, check=True)
        private_key = private_key_result.stdout.strip()
        
        public_key_result = subprocess.run(["wg", "pubkey"], input=private_key, 
                                         capture_output=True, text=True, check=True)
        public_key = public_key_result.stdout.strip()
        
        # Update config
        config_content = config_file.read_text()
        config_content = config_content.replace("GENERATE_THIS_KEY_WITH_wg_genkey", private_key)
        
        # Add server public key comment
        if "# Server Public Key:" not in config_content:
            config_content += f"\n# Server Public Key: {public_key}\n"
        
        config_file.write_text(config_content)
        
        logger.info(f"Generated WireGuard keys")
        logger.info(f"Private Key: {private_key}")
        logger.info(f"Public Key: {public_key}")
        logger.info("Add this public key to your client configurations")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to generate WireGuard keys: {e}")
        return False

def setup_firewall():
    """Setup firewall rules for remote access."""
    try:
        logger.info("Setting up firewall rules...")
        
        # Allow WireGuard port
        subprocess.run([
            "sudo", "ufw", "allow", "51820/udp", "comment", "WireGuard"
        ], check=True)
        
        # Allow API port
        subprocess.run([
            "sudo", "ufw", "allow", "8080/tcp", "comment", "ARCHER API"
        ], check=True)
        
        # Enable firewall
        subprocess.run(["sudo", "ufw", "--force", "enable"], check=True)
        
        logger.info("Firewall rules configured successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to setup firewall: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="ARCHER Remote Access Management")
    parser.add_argument("command", choices=["start", "stop", "status", "setup", "install"], 
                       help="Command to execute")
    parser.add_argument("--tunnel", choices=["wireguard", "zerotier"], 
                       help="Specify tunnel type")
    parser.add_argument("--install-deps", action="store_true", 
                       help="Install missing dependencies")
    
    args = parser.parse_args()
    
    # Set tunnel type if specified
    if args.tunnel:
        os.environ["TUNNEL_TYPE"] = args.tunnel
        logger.info(f"Using tunnel type: {args.tunnel}")
    
    # Check dependencies
    missing_deps = check_dependencies()
    if missing_deps:
        logger.warning(f"Missing dependencies: {', '.join(missing_deps)}")
        if args.install_deps:
            logger.info("Installing missing dependencies...")
            for dep in missing_deps:
                if dep == "wireguard":
                    install_wireguard()
                elif dep == "zerotier":
                    install_zerotier()
                elif dep == "python packages":
                    install_python_packages()
            
            # Recheck dependencies
            missing_deps = check_dependencies()
            if missing_deps:
                logger.error(f"Still missing dependencies: {', '.join(missing_deps)}")
                sys.exit(1)
        else:
            logger.error("Use --install-deps to install missing dependencies")
            sys.exit(1)
    
    # Handle commands
    if args.command == "start":
        logger.info("Starting ARCHER remote access...")
        start_remote_access()
        
        # Wait a bit and check status
        time.sleep(2)
        status = get_remote_access_status()
        logger.info(f"Remote access status: {status}")
        
    elif args.command == "stop":
        logger.info("Stopping ARCHER remote access...")
        stop_remote_access()
        
    elif args.command == "status":
        status = get_remote_access_status()
        print(json.dumps(status, indent=2))
        
    elif args.command == "setup":
        logger.info("Setting up ARCHER remote access...")
        
        # Generate keys
        if os.getenv("TUNNEL_TYPE", "wireguard") == "wireguard":
            if not generate_wireguard_keys():
                logger.error("Failed to generate WireGuard keys")
                sys.exit(1)
        
        # Setup firewall
        if not setup_firewall():
            logger.warning("Firewall setup may require manual configuration")
        
        logger.info("Setup complete!")
        logger.info("1. Configure your mobile device with the tunnel settings")
        logger.info("2. Start the remote access server: python manage_remote_access.py start")
        logger.info("3. Access the web interface from your mobile browser")
        
    elif args.command == "install":
        logger.info("Installing all dependencies...")
        
        # Install system dependencies
        if not install_wireguard():
            logger.warning("WireGuard installation failed")
        
        if not install_zerotier():
            logger.warning("ZeroTier installation failed")
        
        # Install Python dependencies
        if not install_python_packages():
            logger.warning("Python package installation failed")
        
        logger.info("Installation complete!")

if __name__ == "__main__":
    main()