import os
import ast
import sys
import importlib.util

def get_imports_from_file(filepath):
    """Parse a python file and extract all top-level imported module names."""
    with open(filepath, 'r', encoding='utf-8') as f:
        try:
            tree = ast.parse(f.read())
        except Exception as e:
            print(f"⚠️  Could not parse {filepath}: {e}")
            return set()

    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split('.')[0])
    return imports

def check_installed(module_name):
    """Check if a module is installed and loadable."""
    # Ignore standard library guesses (not perfect, but reduces noise)
    sys_modules = {'os', 'sys', 'json', 'time', 'logging', 'pathlib', 'typing', 
                   'asyncio', 'threading', 'subprocess', 're', 'abc', 'enum'}
    if module_name in sys_modules:
        return True
        
    try:
        spec = importlib.util.find_spec(module_name)
        return spec is not None
    except ImportError:
        return False

def main():
    src_dir = "src"
    print(f"🔍 Scanning {src_dir} for runtime dependencies...")
    
    all_imports = set()
    for root, _, files in os.walk(src_dir):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file)
                all_imports.update(get_imports_from_file(path))

    print(f"📦 Found {len(all_imports)} unique imports.")
    
    missing = []
    for module in sorted(list(all_imports)):
        # Map imports to packages where names differ (e.g. cv2 -> opencv-python)
        # This is a basic heuristic list
        if module == "cv2": check_mod = "cv2" # usually works if installed
        elif module == "sounddevice": check_mod = "sounddevice"
        else: check_mod = module

        if not check_installed(check_mod):
            # Double check if it's a local module (part of src)
            if not os.path.exists(os.path.join(src_dir, module)) and \
               not os.path.exists(os.path.join(src_dir, "voice", module)):
                missing.append(module)

    print("-" * 40)
    if missing:
        print("❌ CRITICAL: MISSING RUNTIME DEPENDENCIES")
        for m in missing:
            print(f" - {m}")
        print("\nRecommended Action: pip install [package_name]")
    else:
        print("✅ All imports appear to be installed.")
    print("-" * 40)

if __name__ == "__main__":
    main()