#!/usr/bin/env python3
"""
Create Windows Shortcuts for ARCHER

Creates start menu shortcut and desktop icon for easy ARCHER launch.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import platform


def create_windows_shortcuts():
    """Create Windows shortcuts for ARCHER."""
    
    # Check if running on Windows
    if platform.system() != "Windows":
        print(" This script is for Windows only")
        return False
        
    print("Creating Windows shortcuts for ARCHER...")
    
    # Get current directory
    archer_root = Path(__file__).parent.parent
    main_py = archer_root / "src" / "main.py"
    
    if not main_py.exists():
        print(f" Main file not found: {main_py}")
        return False
        
    # Create shortcut target (batch file for better compatibility)
    batch_content = f"""@echo off
cd /d "{archer_root}"
python src/main.py
pause
"""
    
    batch_file = archer_root / "launch_archer.bat"
    with open(batch_file, "w") as f:
        f.write(batch_content)
        
    print(f" Created batch file: {batch_file}")
    
    # Create desktop shortcut
    desktop = Path.home() / "Desktop"
    shortcut_name = "ARCHER Assistant"
    shortcut_path = desktop / f"{shortcut_name}.lnk"
    
    # Use PowerShell to create shortcut
    ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut('{shortcut_path}')
$Shortcut.TargetPath = '{batch_file}'
$Shortcut.WorkingDirectory = '{archer_root}'
$Shortcut.Description = 'Launch ARCHER AI Assistant'
$Shortcut.IconLocation = '{archer_root}/assets/archer_icon.ico'
$Shortcut.Save()
"""
    
    try:
        subprocess.run(["powershell", "-Command", ps_script], check=True)
        print(f" Created desktop shortcut: {shortcut_path}")
    except subprocess.CalledProcessError as e:
        print(f" Could not create desktop shortcut: {e}")
        print("   Trying alternative method...")
        
        # Alternative: Create VBS script
        vbs_content = f"""
Set WshShell = WScript.CreateObject("WScript.Shell")
Set Shortcut = WshShell.CreateShortcut("{shortcut_path}")
Shortcut.TargetPath = "{batch_file}"
Shortcut.WorkingDirectory = "{archer_root}"
Shortcut.Description = "Launch ARCHER AI Assistant"
Shortcut.IconLocation = "{archer_root}/assets/archer_icon.ico"
Shortcut.Save
"""
        vbs_file = archer_root / "create_shortcut.vbs"
        with open(vbs_file, "w") as f:
            f.write(vbs_content)
            
        try:
            subprocess.run(["wscript", str(vbs_file)], check=True)
            print(f" Created desktop shortcut via VBS: {shortcut_path}")
        except:
            print(f" Failed to create desktop shortcut")
            return False
    
    # Create start menu shortcut
    start_menu = Path(os.getenv("APPDATA", Path.home() / "AppData" / "Roaming")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "ARCHER"
    start_menu.mkdir(parents=True, exist_ok=True)
    start_menu_shortcut = start_menu / f"{shortcut_name}.lnk"
    
    ps_script_start = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut('{start_menu_shortcut}')
$Shortcut.TargetPath = '{batch_file}'
$Shortcut.WorkingDirectory = '{archer_root}'
$Shortcut.Description = 'Launch ARCHER AI Assistant'
$Shortcut.IconLocation = '{archer_root}/assets/archer_icon.ico'
$Shortcut.Save()
"""
    
    try:
        subprocess.run(["powershell", "-Command", ps_script_start], check=True)
        print(f" Created start menu shortcut: {start_menu_shortcut}")
    except subprocess.CalledProcessError as e:
        print(f" Could not create start menu shortcut: {e}")
    
    # Create icon file if it doesn't exist
    icon_file = archer_root / "assets" / "archer_icon.ico"
    if not icon_file.exists():
        # Create a simple icon using Python
        try:
            from PIL import Image, ImageDraw
            
            # Create a simple ARCHER icon
            img = Image.new('RGB', (256, 256), (0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Draw ARCHER logo (simple design)
            draw.ellipse([(50, 50), (200, 200)], fill=(0, 0, 255), outline=(255, 255, 255), width=5)
            draw.text((100, 100), "A", fill=(255, 255, 255), font_size=100)
            
            # Save as ICO
            icon_file.parent.mkdir(exist_ok=True)
            img.save(icon_file, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            print(f" Created ARCHER icon: {icon_file}")
        except ImportError:
            print(" PIL not available, using default icon")
            # Copy a default icon if available
            default_icons = [
                "assets/archer_icon.png",
                "assets/icon.png",
                "assets/logo.png"
            ]
            for default_icon in default_icons:
                default_path = archer_root / default_icon
                if default_path.exists():
                    shutil.copy(default_path, icon_file)
                    print(f" Copied icon from {default_icon}")
                    break
    
    print("\n ARCHER shortcuts created successfully!")
    print(f"   Desktop: {shortcut_path}")
    print(f"   Start Menu: {start_menu_shortcut}")
    print(f"   Launch: Double-click the desktop icon or find ARCHER in the start menu")
    
    return True


def create_linux_shortcuts():
    """Create Linux desktop shortcuts."""
    print("🐧 Creating Linux desktop shortcuts...")
    
    archer_root = Path(__file__).parent.parent
    main_py = archer_root / "src" / "main.py"
    
    if not main_py.exists():
        print(f" Main file not found: {main_py}")
        return False
        
    # Create desktop entry
    desktop_entry = """[Desktop Entry]
Version=1.0
Type=Application
Name=ARCHER Assistant
Comment=Launch ARCHER AI Assistant
Exec=python3 {main_py}
Path={archer_root}
Icon={archer_root}/assets/archer_icon.ico
Terminal=true
Categories=Utility;AI;Assistant;
"""
    
    desktop_dir = Path.home() / "Desktop"
    desktop_file = desktop_dir / "archer.desktop"
    
    with open(desktop_file, "w") as f:
        f.write(desktop_entry)
        
    # Make executable
    os.chmod(desktop_file, 0o755)
    
    print(f" Created Linux desktop shortcut: {desktop_file}")
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("ARCHER Shortcut Creator")
    print("=" * 60)
    
    if platform.system() == "Windows":
        success = create_windows_shortcuts()
    elif platform.system() == "Linux":
        success = create_linux_shortcuts()
    else:
        print(" Unsupported operating system")
        success = False
        
    if success:
        print("\n Setup complete! You can now launch ARCHER from your desktop or start menu.")
    else:
        print("\n Shortcut creation failed. You can still launch ARCHER manually:")
        print(f"   cd {Path(__file__).parent.parent}")
        print("   python src/main.py")