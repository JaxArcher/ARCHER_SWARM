"""
ARCHER SWARM 2.0 - Main GUI Launcher
"""
import sys
import subprocess
from pathlib import Path

if __name__ == '__main__':
    # Launch the desktop GUI (your most recent one)
    gui_file = 'archer_desktop_gui.py'
    
    if Path(gui_file).exists():
        print(f'Launching {gui_file}...')
        # Run it with the current Python interpreter
        subprocess.run([sys.executable, gui_file])
    else:
        print(f'ERROR: {gui_file} not found!')
        print('Available GUI files:')
        for f in Path('.').glob('*gui*.py'):
            print(f'  - {f.name}')
