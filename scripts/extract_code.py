import re
import os
from pathlib import Path

def extract_code_from_md(md_file):
    content = Path(md_file).read_text(encoding="utf-8")
    # Regex to find code blocks with filenames
    # Matches: ```python:src/file.py OR # src/file.py inside the block
    pattern = r"```(?:python)?\s*(?:#\s*)?([a-zA-Z0-9_/.]+)[\s\S]*?\n([\s\S]*?)```"
    
    matches = re.findall(pattern, content)
    
    if not matches:
        print("⚠️ No code blocks with filenames found.")
        return

    for filename, code in matches:
        # Clean up filename
        filename = filename.strip().lstrip("#").strip()
        file_path = Path(filename)
        
        # Create dir and write file
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(code.strip(), encoding="utf-8")
        print(f"✅ Extracted: {file_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python extract_code.py <path_to_md>")
    else:
        extract_code_from_md(sys.argv[1])