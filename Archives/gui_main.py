"""
ARCHER SWARM 2.0 - Main GUI Launcher
"""
import sys
import subprocess
from pathlib import Path

def main():
    # Try to launch the new integrated GUI first
    try:
        print('Launching integrated ARCHER system with GUI...')
        # Run the main entry point which includes GUI
        subprocess.run([sys.executable, 'src/main.py'])
    except Exception as e:
        print(f'Failed to launch integrated system: {e}')
        
        # Fallback to desktop GUI
        gui_file = 'archer_desktop_gui.py'
        if Path(gui_file).exists():
            print(f'Falling back to {gui_file}...')
            subprocess.run([sys.executable, gui_file])
        else:
            print(f'ERROR: {gui_file} not found!')
            print('Available GUI files:')
            for f in Path('.').glob('*gui*.py'):
                print(f'  - {f.name}')

if __name__ == '__main__':
    main()
