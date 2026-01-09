#!/usr/bin/env python3

import os
import ast
from pathlib import Path
from typing import Dict, List, Set, Tuple
import re

# Configuration
PROJECT_ROOT = "/mnt/d/ARCHER_SWARM"
EXCLUDE_DIRS = {
    '.venv', 'venv', 'env', '.venv_gui', '__pycache__', 'node_modules', '.git',
    'site-packages', 'build', 'dist', '.egg-info', 'pytorch', 'pytorch_build_env',
    'data', 'logs', 'checkpoints', 'chroma_data', 'ollama_data', '.idea', '.vscode',
    'index-tts', 'models', 'backup', 'Archives', 'audits', 'reports', 'tasks',
    'tests', 'scripts', 'config', 'kubernetes', 'nginx', 'monitoring', 'qc',
    'backend_data', 'modules', 'assets', 'docker', 'gui', 'web', 'audits'
}

def is_excluded_path(path: str) -> bool:
    """Check if path should be excluded"""
    parts = path.split(os.sep)
    for part in parts:
        if part in EXCLUDE_DIRS:
            return True
        if part.startswith('.') and part not in ['.env', '.yaml', '.yml', '.json', '.toml']:
            return True
    return False

def get_directory_tree(root: str, max_depth: int = 3) -> str:
    """Generate directory tree for our custom code"""
    tree = []
    
    def _build_tree(path: str, depth: int = 0):
        if depth > max_depth:
            return
        
        try:
            items = os.listdir(path)
        except (PermissionError, FileNotFoundError):
            return
        
        # Filter out excluded items
        filtered_items = []
        for item in items:
            item_path = os.path.join(path, item)
            rel_path = os.path.relpath(item_path, root)
            if not is_excluded_path(rel_path):
                filtered_items.append(item)
        
        # Sort directories first, then files
        dirs = []
        files = []
        for item in filtered_items:
            item_path = os.path.join(path, item)
            if os.path.isdir(item_path):
                dirs.append(item)
            else:
                files.append(item)
        
        # Add to tree
        for i, item in enumerate(dirs + files):
            is_last = (i == len(dirs + files) - 1)
            prefix = "    " * (depth - 1) + ("└── " if is_last else "├── ")
            tree.append(f"{prefix}{item}")
            
            if os.path.isdir(os.path.join(path, item)):
                _build_tree(os.path.join(path, item), depth + 1)
    
    _build_tree(root, 1)
    return "\n".join(tree)

def get_file_manifest(root: str) -> List[Dict]:
    """Generate file manifest with classes and functions"""
    manifest = []
    
    for root_dir, dirs, files in os.walk(root):
        # Filter out excluded directories
        dirs[:] = [d for d in dirs if not is_excluded_path(os.path.join(root_dir, d))]
        
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root_dir, file)
                rel_path = os.path.relpath(file_path, root)
                
                if is_excluded_path(rel_path):
                    continue
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except (UnicodeDecodeError, PermissionError):
                    continue
                
                # Parse Python file
                try:
                    tree = ast.parse(content)
                except SyntaxError:
                    continue
                
                classes = []
                functions = []
                dependencies = set()
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        classes.append(node.name)
                    elif isinstance(node, ast.FunctionDef):
                        if not node.name.startswith('_'):
                            functions.append(node.name)
                    elif isinstance(node, ast.Import):
                        for alias in node.names:
                            dependencies.add(alias.name)
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            dependencies.add(node.module)
                
                # Get purpose from docstring or first comment
                purpose = ""
                if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Str):
                    purpose = tree.body[0].value.s.strip()
                elif tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
                    purpose = str(tree.body[0].value).strip()
                
                # Clean up purpose
                purpose = purpose.split('\n')[0] if purpose else "No description"
                
                manifest.append({
                    'file': rel_path,
                    'purpose': purpose,
                    'classes': classes,
                    'functions': functions,
                    'dependencies': list(dependencies)
                })
    
    return manifest

def get_class_dictionary(manifest: List[Dict]) -> Dict:
    """Extract class information"""
    classes = {}
    
    for entry in manifest:
        file_path = entry['file']
        
        try:
            with open(os.path.join(PROJECT_ROOT, file_path), 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        
        try:
            tree = ast.parse(content)
        except SyntaxError:
            continue
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Get parent class
                parent_class = "None"
                if node.bases:
                    for base in node.bases:
                        if isinstance(base, ast.Name):
                            parent_class = base.id
                            break
                        elif isinstance(base, ast.Attribute):
                            parent_class = ast.unparse(base)
                            break
                
                # Get purpose from class docstring
                purpose = ""
                if node.body and isinstance(node.body[0], ast.Expr):
                    if isinstance(node.body[0].value, ast.Str):
                        purpose = node.body[0].value.s.strip()
                    elif isinstance(node.body[0].value, ast.Constant):
                        purpose = str(node.body[0].value).strip()
                
                # Get key methods
                methods = []
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and not item.name.startswith('_'):
                        methods.append(item.name)
                
                classes[node.name] = {
                    'file': file_path,
                    'parent': parent_class,
                    'purpose': purpose.split('\n')[0] if purpose else "No description",
                    'methods': methods
                }
    
    return classes

def get_module_dependency_map(manifest: List[Dict]) -> Dict:
    """Build dependency map between our modules"""
    dependency_map = {}
    
    for entry in manifest:
        file_path = entry['file']
        dependencies = []
        
        try:
            with open(os.path.join(PROJECT_ROOT, file_path), 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        
        # Look for imports of our custom modules
        for line in content.split('\n'):
            line = line.strip()
            if line.startswith('from ') or line.startswith('import '):
                # Extract module path
                if line.startswith('from '):
                    parts = line.split()
                    if len(parts) >= 2:
                        module_path = parts[1]
                        # Check if this is our custom module
                        if module_path.startswith('backend.') or module_path.startswith('src.') or module_path.startswith('gui.'):
                            dependencies.append(module_path)
                elif line.startswith('import '):
                    parts = line.split()
                    if len(parts) >= 2:
                        module_path = parts[1].split('.')[0]
                        # Check if this is our custom module
                        if module_path in ['backend', 'src', 'gui', 'voice', 'agents']:
                            dependencies.append(module_path)
        
        if dependencies:
            dependency_map[file_path] = dependencies
    
    return dependency_map

def get_external_dependencies() -> Dict:
    """Get external dependencies from requirements files"""
    requirements_files = ['requirements.txt', 'requirements-dev.txt', 'requirements-test.txt']
    dependencies = {}
    
    for req_file in requirements_files:
        req_path = os.path.join(PROJECT_ROOT, req_file)
        if os.path.exists(req_path):
            with open(req_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Extract package name
                        package = line.split()[0]
                        category = "Other"
                        
                        # Categorize
                        if package in ['fastapi', 'uvicorn', 'pydantic', 'httpx']:
                            category = "Core"
                        elif package in ['langchain', 'openai', 'anthropic', 'google-generativeai']:
                            category = "LLM"
                        elif package in ['faster-whisper', 'sounddevice', 'pygame', 'openwakeword']:
                            category = "Voice"
                        elif package in ['PyQt6', 'pyvista', 'pyvistaqt']:
                            category = "GUI"
                        elif package in ['opencv-python', 'mediapipe', 'deepface']:
                            category = "Vision"
                        elif package in ['chromadb', 'pinecone-client', 'sentence-transformers']:
                            category = "Memory"
                        elif package in ['numpy', 'pandas', 'scipy']:
                            category = "Data"
                        
                        if category not in dependencies:
                            dependencies[category] = []
                        dependencies[category].append(package)
    
    return dependencies

def get_config_files() -> List[Dict]:
    """Get configuration files"""
    config_files = []
    
    # Look for common config file extensions
    extensions = ['.env', '.yaml', '.yml', '.json', '.toml', '.ini', '.cfg']
    
    for root_dir, dirs, files in os.walk(PROJECT_ROOT):
        # Skip excluded directories
        dirs[:] = [d for d in dirs if not is_excluded_path(os.path.join(root_dir, d))]
        
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                file_path = os.path.join(root_dir, file)
                rel_path = os.path.relpath(file_path, PROJECT_ROOT)
                
                if is_excluded_path(rel_path):
                    continue
                
                # Get purpose
                purpose = "Configuration file"
                if file == '.env':
                    purpose = "Environment variables"
                elif file == 'docker-compose.yml':
                    purpose = "Container orchestration"
                
                config_files.append({
                    'file': rel_path,
                    'purpose': purpose
                })
    
    return config_files

def check_import_health(manifest: List[Dict]) -> Dict:
    """Check import health for each file"""
    import_health = {}
    
    for entry in manifest:
        file_path = os.path.join(PROJECT_ROOT, entry['file'])
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        
        broken_imports = []
        working_imports = []
        
        # Parse imports
        lines = content.split('\n')
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if line.startswith('from ') or line.startswith('import '):
                try:
                    # Try to parse the import
                    if line.startswith('from '):
                        # Extract module path
                        parts = line.split()
                        if len(parts) >= 2:
                            module_path = parts[1]
                            
                            # Check if this is an internal import that might be broken
                            if module_path.startswith('core.') or module_path.startswith('mcp.'):
                                # Check if the path exists
                                import_path = module_path.replace('.', '/')
                                full_path = os.path.join(PROJECT_ROOT, import_path)
                                if not os.path.exists(full_path):
                                    broken_imports.append(f"Line {line_num}: {line}")
                                else:
                                    working_imports.append(f"Line {line_num}: {line}")
                            else:
                                working_imports.append(f"Line {line_num}: {line}")
                    elif line.startswith('import '):
                        working_imports.append(f"Line {line_num}: {line}")
                except Exception:
                    broken_imports.append(f"Line {line_num}: {line}")
        
        if broken_imports or working_imports:
            import_health[entry['file']] = {
                'broken': broken_imports,
                'working': working_imports
            }
    
    return import_health

def get_entry_points(manifest: List[Dict]) -> List[Dict]:
    """Find entry points (files with main blocks)"""
    entry_points = []
    
    for entry in manifest:
        file_path = os.path.join(PROJECT_ROOT, entry['file'])
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        
        # Look for main block
        if 'if __name__ == "__main__":' in content or "if __name__ == '__main__':" in content:
            # Get purpose from docstring
            purpose = entry['purpose']
            
            entry_points.append({
                'file': entry['file'],
                'purpose': purpose
            })
    
    return entry_points

def get_api_endpoints(manifest: List[Dict]) -> List[Dict]:
    """Extract API endpoints from FastAPI/Flask files"""
    endpoints = []
    
    for entry in manifest:
        file_path = os.path.join(PROJECT_ROOT, entry['file'])
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        
        # Look for FastAPI route decorators
        route_patterns = [
            r'@app\.get\("([^"]+)"\)',
            r'@app\.post\("([^"]+)"\)',
            r'@app\.put\("([^"]+)"\)',
            r'@app\.delete\("([^"]+)"\)',
            r'@app\.patch\("([^"]+)"\)',
            r'@router\.get\("([^"]+)"\)',
            r'@router\.post\("([^"]+)"\)',
            r'@router\.put\("([^"]+)"\)',
            r'@router\.delete\("([^"]+)"\)',
            r'@router\.patch\("([^"]+)"\)'
        ]
        
        for pattern in route_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                # Find the function name after the decorator
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if match in line:
                        # Look for next function definition
                        for j in range(i+1, min(i+10, len(lines))):
                            if lines[j].strip().startswith('def '):
                                func_name = lines[j].split('def ')[1].split('(')[0]
                                endpoints.append({
                                    'file': entry['file'],
                                    'method': pattern.split('\.')[1].split('\(')[0].upper(),
                                    'path': match,
                                    'function': func_name
                                })
                                break
                        break
    
    return endpoints

def get_environment_variables(manifest: List[Dict]) -> Dict:
    """Extract environment variables"""
    env_vars = {}
    
    for entry in manifest:
        file_path = os.path.join(PROJECT_ROOT, entry['file'])
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        
        # Look for os.getenv or os.environ
        getenv_matches = re.findall(r'os\.getenv\("([^"]+)"', content)
        getenv_matches += re.findall(r'os\.getenv\(\'([^\']+)\'', content)
        
        for var_name in getenv_matches:
            if var_name not in env_vars:
                env_vars[var_name] = {
                    'files': [entry['file']],
                    'default': 'None'
                }
            else:
                env_vars[var_name]['files'].append(entry['file'])
        
        # Look for default values
        default_matches = re.findall(r'os\.getenv\("([^"]+)",\s*"([^"]+)"', content)
        default_matches += re.findall(r'os\.getenv\(\'([^\']+)\'\s*,\s*\'([^\']+)\'', content)
        
        for var_name, default in default_matches:
            if var_name in env_vars:
                env_vars[var_name]['default'] = default
    
    return env_vars

def get_pydantic_models(manifest: List[Dict]) -> List[Dict]:
    """Extract Pydantic models"""
    models = []
    
    for entry in manifest:
        file_path = os.path.join(PROJECT_ROOT, entry['file'])
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        
        try:
            tree = ast.parse(content)
        except SyntaxError:
            continue
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Check if it inherits from BaseModel
                for base in node.bases:
                    if isinstance(base, ast.Attribute):
                        if base.attr == 'BaseModel':
                            # Get fields
                            fields = []
                            for item in node.body:
                                if isinstance(item, ast.AnnAssign):
                                    field_name = item.target.id
                                    field_type = ast.unparse(item.annotation)
                                    fields.append(f"{field_name}: {field_type}")
                            
                            models.append({
                                'file': entry['file'],
                                'model': node.name,
                                'fields': fields
                            })
                            break
    
    return models

def generate_architecture_document():
    """Generate the complete architecture document"""
    
    print("🔍 Generating ARCHER Architecture Documentation...")
    print("=" * 60)
    
    # 1. Directory Tree
    print("📁 Generating directory tree...")
    directory_tree = get_directory_tree(PROJECT_ROOT)
    
    # 2. File Manifest
    print("📋 Generating file manifest...")
    manifest = get_file_manifest(PROJECT_ROOT)
    
    # 3. Class Dictionary
    print("🏗️  Generating class dictionary...")
    classes = get_class_dictionary(manifest)
    
    # 4. Module Dependency Map
    print("🔗 Generating dependency map...")
    dependencies = get_module_dependency_map(manifest)
    
    # 5. External Dependencies
    print("📦 Getting external dependencies...")
    external_deps = get_external_dependencies()
    
    # 6. Configuration Files
    print("⚙️  Getting configuration files...")
    config_files = get_config_files()
    
    # 7. Import Health Check
    print("🩺 Checking import health...")
    import_health = check_import_health(manifest)
    
    # 8. Entry Points
    print("🚪 Finding entry points...")
    entry_points = get_entry_points(manifest)
    
    # 9. API Endpoints
    print("🌐 Extracting API endpoints...")
    api_endpoints = get_api_endpoints(manifest)
    
    # 10. Environment Variables
    print("🔧 Extracting environment variables...")
    env_vars = get_environment_variables(manifest)
    
    # 11. Pydantic Models
    print("📊 Extracting Pydantic models...")
    pydantic_models = get_pydantic_models(manifest)
    
    # Generate Markdown
    print("📝 Generating markdown document...")
    
    md_content = """# ARCHER Architecture Reference

## 1. DIRECTORY TREE

```
ARCHER_COMPLETE/
""" + directory_tree + """
```

## 2. FILE MANIFEST

"""
    
    # Add file manifest
    for entry in sorted(manifest, key=lambda x: x['file']):
        md_content += f"\n### FILE: {entry['file']}\n"
        md_content += f"**PURPOSE**: {entry['purpose']}\n"
        md_content += f"**CLASSES**: {', '.join(entry['classes']) if entry['classes'] else 'None'}\n"
        md_content += f"**FUNCTIONS**: {', '.join(entry['functions']) if entry['functions'] else 'None'}\n"
        md_content += f"**DEPENDENCIES**: {', '.join(entry['dependencies']) if entry['dependencies'] else 'None'}\n"
    
    md_content += "\n## 3. CLASS DICTIONARY\n\n"
    
    # Add class dictionary
    for class_name, class_info in sorted(classes.items()):
        md_content += f"\n### CLASS: {class_name}\n"
        md_content += f"**FILE**: {class_info['file']}\n"
        md_content += f"**PARENT**: {class_info['parent']}\n"
        md_content += f"**PURPOSE**: {class_info['purpose']}\n"
        md_content += f"**KEY METHODS**: {', '.join(class_info['methods']) if class_info['methods'] else 'None'}\n"
    
    md_content += "\n## 4. MODULE DEPENDENCY MAP\n\n"
    
    # Add dependency map
    for file_path, deps in sorted(dependencies.items()):
        md_content += f"\n### {file_path}\n"
        md_content += "**imports**:\n"
        for dep in deps:
            md_content += f"  - {dep}\n"
    
    md_content += "\n## 5. EXTERNAL DEPENDENCIES\n\n"
    
    # Add external dependencies
    for category, packages in external_deps.items():
        md_content += f"\n### {category}\n"
        for package in sorted(packages):
            md_content += f"  - {package}\n"
    
    md_content += "\n## 6. CONFIGURATION FILES\n\n"
    
    # Add configuration files
    for config in config_files:
        md_content += f"\n### {config['file']}\n"
        md_content += f"**PURPOSE**: {config['purpose']}\n"
    
    md_content += "\n## 7. IMPORT HEALTH CHECK\n\n"
    
    # Add import health
    for file_path, health in import_health.items():
        if health['broken']:
            md_content += f"\n### FILE: {file_path}\n"
            md_content += "**BROKEN IMPORTS**:\n"
            for broken in health['broken']:
                md_content += f"  - {broken}\n"
            if health['working']:
                md_content += "**WORKING IMPORTS**:\n"
                for working in health['working'][:5]:  # Limit to 5 examples
                    md_content += f"  - {working}\n"
    
    md_content += "\n## 8. ENTRY POINTS\n\n"
    
    # Add entry points
    for entry in entry_points:
        md_content += f"\n### {entry['file']}\n"
        md_content += f"**PURPOSE**: {entry['purpose']}\n"
    
    md_content += "\n## 9. API ENDPOINTS\n\n"
    
    # Add API endpoints
    for endpoint in api_endpoints:
        md_content += f"\n### {endpoint['method']} {endpoint['path']}\n"
        md_content += f"**FILE**: {endpoint['file']}\n"
        md_content += f"**HANDLER**: {endpoint['function']}\n"
    
    md_content += "\n## 10. ENVIRONMENT VARIABLES\n\n"
    
    # Add environment variables
    for var_name, var_info in env_vars.items():
        md_content += f"\n### {var_name}\n"
        md_content += f"**DEFAULT**: {var_info['default']}\n"
        md_content += f"**USED IN**: {', '.join(var_info['files'])}\n"
    
    md_content += "\n## 11. DATA SCHEMAS (Pydantic Models)\n\n"
    
    # Add Pydantic models
    for model in pydantic_models:
        md_content += f"\n### {model['model']}\n"
        md_content += f"**FILE**: {model['file']}\n"
        md_content += f"**FIELDS**:\n"
        for field in model['fields']:
            md_content += f"  - {field}\n"
    
    # Save to file
    output_path = os.path.join(PROJECT_ROOT, "docs", "ARCHER_Architecture_Reference.md")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    print(f"✅ Architecture documentation generated!")
    print(f"📄 Saved to: {output_path}")
    print(f"📊 Files analyzed: {len(manifest)}")
    print(f"🏗️  Classes found: {len(classes)}")
    print(f"🔗 Dependencies mapped: {len(dependencies)}")
    print(f"⚠️  Import issues found: {sum(len(health['broken']) for health in import_health.values())}")

if __name__ == "__main__":
    generate_architecture_document()