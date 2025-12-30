import sys
from pathlib import Path

# Add project root to path to allow importing from src
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(project_root))

from src.voice.fillers import create_placeholder_fillers

if __name__ == "__main__":
    fillers_dir = Path(__file__).resolve().parent
    print(f"Generating placeholder filler audio in: {fillers_dir}")
    create_placeholder_fillers(fillers_dir, count=4)
    print("Placeholder generation complete.")