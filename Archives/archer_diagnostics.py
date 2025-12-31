#!/usr/bin/env python3
"""
ARCHER Project Diagnostic Script
Investigates file structure, dependencies, and component relationships
to determine what's actively used vs. obsolete
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple
from datetime import datetime
from collections import defaultdict

class ARCHERDiagnostics:
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.findings = {
            "gui_analysis": {},
            "backend_analysis": {},
            "venv_analysis": {},
            "docker_analysis": {},
            "requirements_analysis": {},
            "launch_scripts": {},
            "import_graph": {},
            "file_ages": {},
            "recommendations": []
        }
        
    def analyze_gui_versions(self) -> Dict:
        """Analyze all GUI-related files and determine relationships"""
        print("\n" + "="*60)
        print("ANALYZING GUI VERSIONS")
        print("="*60)
        
        gui_files = {
            "main_files": [],
            "widget_files": [],
            "gui_folders": [],
            "test_files": []
        }
        
        # Find all GUI-related files
        for item in self.project_root.iterdir():
            if item.is_file():
                if any(x in item.name.lower() for x in ['gui', 'window', 'widget', 'orb']):
                    if 'test' in item.name.lower():
                        gui_files["test_files"].append(item)
                    elif 'widget' in item.name.lower():
                        gui_files["widget_files"].append(item)
                    else:
                        gui_files["main_files"].append(item)
            elif item.is_dir():
                if 'gui' in item.name.lower():
                    gui_files["gui_folders"].append(item)
        
        # Analyze each GUI file
        results = {}
        for category, files in gui_files.items():
            results[category] = []
            for file_path in files:
                if file_path.is_file():
                    analysis = self._analyze_python_file(file_path)
                    results[category].append({
                        "name": file_path.name,
                        "path": str(file_path),
                        "size": file_path.stat().st_size,
                        "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                        "imports": analysis["imports"],
                        "classes": analysis["classes"],
                        "functions": analysis["functions"],
                        "lines": analysis["line_count"]
                    })
                else:  # Directory
                    py_files = list(file_path.rglob("*.py"))
                    results[category].append({
                        "name": file_path.name,
                        "path": str(file_path),
                        "files": len(py_files),
                        "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                    })
        
        self.findings["gui_analysis"] = results
        self._print_gui_findings(results)
        return results
    
    def analyze_backend_versions(self) -> Dict:
        """Analyze all backend-related folders and files"""
        print("\n" + "="*60)
        print("ANALYZING BACKEND VERSIONS")
        print("="*60)
        
        backend_items = []
        
        # Find backend folders
        for item in self.project_root.iterdir():
            if item.is_dir() and 'backend' in item.name.lower():
                backend_items.append(item)
        
        # Find backend files in root
        backend_files = [
            "main.py", "graph.py", "master_graph.py", 
            "state_manager.py", "observer.py", "memory_integration.py"
        ]
        
        results = {
            "backend_folders": [],
            "root_backend_files": []
        }
        
        # Analyze backend folders
        for folder in backend_items:
            py_files = list(folder.rglob("*.py"))
            file_details = []
            for py_file in py_files[:5]:  # Sample first 5 files
                analysis = self._analyze_python_file(py_file)
                file_details.append({
                    "name": py_file.name,
                    "lines": analysis["line_count"],
                    "classes": len(analysis["classes"]),
                    "functions": len(analysis["functions"])
                })
            
            results["backend_folders"].append({
                "name": folder.name,
                "path": str(folder),
                "files": len(py_files),
                "modified": datetime.fromtimestamp(folder.stat().st_mtime).isoformat(),
                "sample_files": file_details
            })
        
        # Analyze root backend files
        for filename in backend_files:
            file_path = self.project_root / filename
            if file_path.exists():
                analysis = self._analyze_python_file(file_path)
                results["root_backend_files"].append({
                    "name": filename,
                    "size": file_path.stat().st_size,
                    "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                    "lines": analysis["line_count"],
                    "classes": analysis["classes"],
                    "imports": analysis["imports"][:10]  # First 10 imports
                })
        
        self.findings["backend_analysis"] = results
        self._print_backend_findings(results)
        return results
    
    def analyze_virtual_environments(self) -> Dict:
        """Analyze all virtual environment folders"""
        print("\n" + "="*60)
        print("ANALYZING VIRTUAL ENVIRONMENTS")
        print("="*60)
        
        venv_folders = []
        
        for item in self.project_root.iterdir():
            if item.is_dir() and ('venv' in item.name.lower() or item.name in ['pytorch_build_env', 'pytorch_source']):
                venv_folders.append(item)
        
        results = []
        for venv in venv_folders:
            # Check for site-packages to see what's installed
            site_packages = venv / "Lib" / "site-packages"
            if not site_packages.exists():
                site_packages = venv / "lib" / "python3.11" / "site-packages"  # Linux style
            
            packages = []
            if site_packages.exists():
                # Sample some key packages
                for pkg_dir in site_packages.iterdir():
                    if pkg_dir.is_dir() and not pkg_dir.name.startswith('_'):
                        packages.append(pkg_dir.name)
                        if len(packages) >= 20:  # Sample first 20
                            break
            
            results.append({
                "name": venv.name,
                "path": str(venv),
                "size_mb": sum(f.stat().st_size for f in venv.rglob('*') if f.is_file()) / (1024*1024),
                "modified": datetime.fromtimestamp(venv.stat().st_mtime).isoformat(),
                "has_site_packages": site_packages.exists(),
                "sample_packages": sorted(packages)[:20]
            })
        
        self.findings["venv_analysis"] = results
        self._print_venv_findings(results)
        return results
    
    def analyze_docker_configs(self) -> Dict:
        """Analyze Docker-related files"""
        print("\n" + "="*60)
        print("ANALYZING DOCKER CONFIGURATIONS")
        print("="*60)
        
        docker_files = []
        
        for item in self.project_root.iterdir():
            if item.is_file():
                if 'docker' in item.name.lower() or item.name == 'Dockerfile':
                    docker_files.append(item)
        
        results = []
        for docker_file in docker_files:
            content = ""
            try:
                content = docker_file.read_text()[:1000]  # First 1000 chars
            except:
                pass
            
            results.append({
                "name": docker_file.name,
                "size": docker_file.stat().st_size,
                "modified": datetime.fromtimestamp(docker_file.stat().st_mtime).isoformat(),
                "preview": content,
                "references": self._find_references_to_file(docker_file.name)
            })
        
        self.findings["docker_analysis"] = results
        self._print_docker_findings(results)
        return results
    
    def analyze_requirements_files(self) -> Dict:
        """Analyze all requirements files and their relationships"""
        print("\n" + "="*60)
        print("ANALYZING REQUIREMENTS FILES")
        print("="*60)
        
        req_files = []
        
        for item in self.project_root.iterdir():
            if item.is_file() and 'requirement' in item.name.lower():
                req_files.append(item)
        
        results = []
        for req_file in req_files:
            try:
                content = req_file.read_text()
                lines = [l.strip() for l in content.split('\n') if l.strip() and not l.strip().startswith('#')]
                
                results.append({
                    "name": req_file.name,
                    "size": req_file.stat().st_size,
                    "modified": datetime.fromtimestamp(req_file.stat().st_mtime).isoformat(),
                    "packages": len(lines),
                    "sample_packages": lines[:15]  # First 15 packages
                })
            except Exception as e:
                results.append({
                    "name": req_file.name,
                    "error": str(e)
                })
        
        self.findings["requirements_analysis"] = results
        self._print_requirements_findings(results)
        return results
    
    def analyze_launch_scripts(self) -> Dict:
        """Analyze launch scripts to determine entry points"""
        print("\n" + "="*60)
        print("ANALYZING LAUNCH SCRIPTS")
        print("="*60)
        
        launch_files = []
        
        for item in self.project_root.iterdir():
            if item.is_file():
                if any(x in item.name.lower() for x in ['launch', 'start', 'run']) or item.suffix in ['.bat', '.sh']:
                    launch_files.append(item)
        
        results = []
        for launch_file in launch_files:
            try:
                content = launch_file.read_text()
                
                # Extract what it launches
                launches = []
                if launch_file.suffix == '.bat':
                    # Look for python commands
                    for line in content.split('\n'):
                        if 'python' in line.lower():
                            launches.append(line.strip())
                elif launch_file.suffix == '.py':
                    # Look for subprocess calls or imports
                    for line in content.split('\n'):
                        if any(x in line for x in ['subprocess', 'os.system', 'import']):
                            launches.append(line.strip())
                
                results.append({
                    "name": launch_file.name,
                    "type": launch_file.suffix,
                    "size": launch_file.stat().st_size,
                    "modified": datetime.fromtimestamp(launch_file.stat().st_mtime).isoformat(),
                    "launches": launches[:10],
                    "preview": content[:500]
                })
            except Exception as e:
                results.append({
                    "name": launch_file.name,
                    "error": str(e)
                })
        
        self.findings["launch_scripts"] = results
        self._print_launch_findings(results)
        return results
    
    def build_import_graph(self) -> Dict:
        """Build a graph of which files import which"""
        print("\n" + "="*60)
        print("BUILDING IMPORT DEPENDENCY GRAPH")
        print("="*60)
        
        python_files = list(self.project_root.glob("*.py"))
        
        import_graph = {}
        for py_file in python_files:
            if py_file.name.startswith('test_'):
                continue
                
            analysis = self._analyze_python_file(py_file)
            local_imports = [imp for imp in analysis["imports"] if not imp.startswith(('from ', 'import sys', 'import os'))]
            
            import_graph[py_file.name] = {
                "imports": local_imports,
                "imported_by": []
            }
        
        # Find reverse dependencies
        for file_name, data in import_graph.items():
            for imp in data["imports"]:
                # Try to match import to file
                for other_file in import_graph.keys():
                    if other_file.replace('.py', '') in imp:
                        import_graph[other_file]["imported_by"].append(file_name)
        
        self.findings["import_graph"] = import_graph
        self._print_import_graph(import_graph)
        return import_graph
    
    def analyze_file_ages(self) -> Dict:
        """Analyze when files were last modified to find stale code"""
        print("\n" + "="*60)
        print("ANALYZING FILE AGES")
        print("="*60)
        
        age_groups = {
            "very_recent": [],  # < 7 days
            "recent": [],       # < 30 days
            "old": [],          # < 90 days
            "very_old": []      # > 90 days
        }
        
        now = datetime.now().timestamp()
        
        for py_file in self.project_root.glob("*.py"):
            mtime = py_file.stat().st_mtime
            age_days = (now - mtime) / 86400
            
            file_info = {
                "name": py_file.name,
                "age_days": int(age_days),
                "modified": datetime.fromtimestamp(mtime).isoformat()
            }
            
            if age_days < 7:
                age_groups["very_recent"].append(file_info)
            elif age_days < 30:
                age_groups["recent"].append(file_info)
            elif age_days < 90:
                age_groups["old"].append(file_info)
            else:
                age_groups["very_old"].append(file_info)
        
        self.findings["file_ages"] = age_groups
        self._print_age_findings(age_groups)
        return age_groups
    
    def _analyze_python_file(self, file_path: Path) -> Dict:
        """Analyze a Python file for imports, classes, functions"""
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            imports = re.findall(r'^(?:from|import)\s+[\w.]+', content, re.MULTILINE)
            classes = re.findall(r'^class\s+(\w+)', content, re.MULTILINE)
            functions = re.findall(r'^def\s+(\w+)', content, re.MULTILINE)
            
            return {
                "imports": imports,
                "classes": classes,
                "functions": functions,
                "line_count": len(content.split('\n'))
            }
        except Exception as e:
            return {
                "imports": [],
                "classes": [],
                "functions": [],
                "line_count": 0,
                "error": str(e)
            }
    
    def _find_references_to_file(self, filename: str) -> List[str]:
        """Find other files that reference this file"""
        references = []
        for py_file in self.project_root.glob("*.py"):
            try:
                content = py_file.read_text()
                if filename in content:
                    references.append(py_file.name)
            except:
                pass
        return references
    
    def _print_gui_findings(self, results: Dict):
        """Print GUI analysis results"""
        print("\n📱 GUI ANALYSIS:")
        for category, items in results.items():
            if items:
                print(f"\n  {category.upper().replace('_', ' ')}:")
                for item in items:
                    print(f"    - {item['name']}")
                    if 'lines' in item:
                        print(f"      Lines: {item['lines']}, Classes: {len(item.get('classes', []))}")
    
    def _print_backend_findings(self, results: Dict):
        """Print backend analysis results"""
        print("\n⚙️  BACKEND ANALYSIS:")
        
        if results['backend_folders']:
            print("\n  BACKEND FOLDERS:")
            for folder in results['backend_folders']:
                print(f"    - {folder['name']}: {folder['files']} Python files")
        
        if results['root_backend_files']:
            print("\n  ROOT BACKEND FILES:")
            for file in results['root_backend_files']:
                print(f"    - {file['name']}: {file['lines']} lines")
    
    def _print_venv_findings(self, results: List[Dict]):
        """Print virtual environment analysis"""
        print("\n🐍 VIRTUAL ENVIRONMENTS:")
        for venv in results:
            print(f"\n  {venv['name']}:")
            print(f"    Size: {venv['size_mb']:.1f} MB")
            print(f"    Has packages: {venv['has_site_packages']}")
            if venv['sample_packages']:
                print(f"    Sample packages: {', '.join(venv['sample_packages'][:5])}...")
    
    def _print_docker_findings(self, results: List[Dict]):
        """Print Docker analysis"""
        print("\n🐳 DOCKER FILES:")
        for docker in results:
            print(f"\n  {docker['name']}:")
            print(f"    Modified: {docker['modified']}")
            if docker.get('references'):
                print(f"    Referenced by: {', '.join(docker['references'])}")
    
    def _print_requirements_findings(self, results: List[Dict]):
        """Print requirements analysis"""
        print("\n📦 REQUIREMENTS FILES:")
        for req in results:
            print(f"\n  {req['name']}:")
            if 'packages' in req:
                print(f"    Packages: {req['packages']}")
                print(f"    Sample: {', '.join(req['sample_packages'][:3])}...")
    
    def _print_launch_findings(self, results: List[Dict]):
        """Print launch script analysis"""
        print("\n🚀 LAUNCH SCRIPTS:")
        for launch in results:
            print(f"\n  {launch['name']} ({launch.get('type', 'unknown')}):")
            if 'launches' in launch and launch['launches']:
                print(f"    Commands:")
                for cmd in launch['launches'][:3]:
                    print(f"      {cmd}")
    
    def _print_import_graph(self, graph: Dict):
        """Print import dependency graph"""
        print("\n🔗 IMPORT DEPENDENCIES (Top 10 most imported files):")
        
        # Sort by most imported
        sorted_files = sorted(graph.items(), key=lambda x: len(x[1]['imported_by']), reverse=True)
        
        for file_name, data in sorted_files[:10]:
            if data['imported_by']:
                print(f"\n  {file_name}:")
                print(f"    Imported by: {', '.join(data['imported_by'][:5])}")
    
    def _print_age_findings(self, age_groups: Dict):
        """Print file age analysis"""
        print("\n📅 FILE AGE DISTRIBUTION:")
        for category, files in age_groups.items():
            if files:
                print(f"\n  {category.upper().replace('_', ' ')} ({len(files)} files):")
                for file in files[:5]:
                    print(f"    - {file['name']}: {file['age_days']} days old")
    
    def generate_recommendations(self) -> List[str]:
        """Generate cleanup recommendations based on analysis"""
        print("\n" + "="*60)
        print("GENERATING RECOMMENDATIONS")
        print("="*60)
        
        recommendations = []
        
        # GUI recommendations
        gui = self.findings.get("gui_analysis", {})
        if gui.get("test_files"):
            recommendations.append(f"✅ SAFE TO REMOVE: {len(gui['test_files'])} GUI test files")
        
        gui_folders = gui.get("gui_folders", [])
        if len(gui_folders) > 1:
            recommendations.append(f"⚠️  REVIEW NEEDED: Multiple GUI folders found ({len(gui_folders)}). Determine which is production.")
        
        # Backend recommendations
        backend = self.findings.get("backend_analysis", {})
        backend_folders = backend.get("backend_folders", [])
        if len(backend_folders) > 1:
            # Find the most recently modified
            most_recent = max(backend_folders, key=lambda x: x['modified'])
            recommendations.append(f"⚠️  REVIEW NEEDED: Multiple backend folders. Most recent: {most_recent['name']}")
        
        # Virtual environment recommendations
        venvs = self.findings.get("venv_analysis", [])
        if len(venvs) > 3:
            recommendations.append(f"⚠️  MULTIPLE VENVS: {len(venvs)} virtual environments found. Consider consolidating.")
        
        # Docker recommendations
        docker_files = self.findings.get("docker_analysis", [])
        docker_composes = [d for d in docker_files if 'docker-compose' in d['name']]
        if len(docker_composes) > 1:
            most_recent = max(docker_composes, key=lambda x: x['modified'])
            recommendations.append(f"⚠️  MULTIPLE DOCKER-COMPOSE: Keep {most_recent['name']} as production")
        
        # Requirements recommendations
        req_files = self.findings.get("requirements_analysis", [])
        if len(req_files) > 3:
            recommendations.append(f"⚠️  MULTIPLE REQUIREMENTS: {len(req_files)} requirements files. Consolidate to: requirements.txt, requirements-dev.txt, requirements-gpu.txt")
        
        # File age recommendations
        age_groups = self.findings.get("file_ages", {})
        very_old = age_groups.get("very_old", [])
        if very_old:
            recommendations.append(f"✅ SAFE TO REMOVE: {len(very_old)} files not modified in 90+ days (likely obsolete)")
        
        # Import graph recommendations
        import_graph = self.findings.get("import_graph", {})
        unused_files = [name for name, data in import_graph.items() if not data['imported_by'] and not data['imports']]
        if unused_files:
            recommendations.append(f"✅ SAFE TO REMOVE: {len(unused_files)} files with no imports/dependencies")
        
        self.findings["recommendations"] = recommendations
        
        print("\n🎯 RECOMMENDATIONS:\n")
        for rec in recommendations:
            print(f"  {rec}")
        
        return recommendations
    
    def save_report(self, output_path: str = None):
        """Save detailed report to file"""
        if output_path is None:
            output_path = self.project_root / f"ARCHER_diagnostic_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(output_path, 'w') as f:
            json.dump(self.findings, f, indent=2)
        
        print(f"\n✅ Detailed report saved to: {output_path}")
        
        # Also create a readable markdown report
        md_path = str(output_path).replace('.json', '.md')
        self._create_markdown_report(md_path)
        print(f"✅ Markdown report saved to: {md_path}")
    
    def _create_markdown_report(self, output_path: str):
        """Create a human-readable markdown report"""
        with open(output_path, 'w') as f:
            f.write("# ARCHER Project Diagnostic Report\n\n")
            f.write(f"**Generated:** {datetime.now().isoformat()}\n\n")
            f.write("---\n\n")
            
            # Recommendations
            f.write("## 🎯 Recommendations\n\n")
            for rec in self.findings.get("recommendations", []):
                f.write(f"- {rec}\n")
            
            # GUI Analysis
            f.write("\n## 📱 GUI Analysis\n\n")
            gui = self.findings.get("gui_analysis", {})
            for category, items in gui.items():
                if items:
                    f.write(f"### {category.title()}\n\n")
                    for item in items:
                        f.write(f"- **{item['name']}**\n")
                        if 'lines' in item:
                            f.write(f"  - Lines: {item['lines']}\n")
                            f.write(f"  - Classes: {len(item.get('classes', []))}\n")
            
            # Backend Analysis
            f.write("\n## ⚙️  Backend Analysis\n\n")
            backend = self.findings.get("backend_analysis", {})
            f.write("### Backend Folders\n\n")
            for folder in backend.get("backend_folders", []):
                f.write(f"- **{folder['name']}**: {folder['files']} files\n")
            
            f.write("\n### Root Backend Files\n\n")
            for file in backend.get("root_backend_files", []):
                f.write(f"- **{file['name']}**: {file['lines']} lines\n")
            
            # Virtual Environments
            f.write("\n## 🐍 Virtual Environments\n\n")
            for venv in self.findings.get("venv_analysis", []):
                f.write(f"### {venv['name']}\n")
                f.write(f"- Size: {venv['size_mb']:.1f} MB\n")
                f.write(f"- Modified: {venv['modified']}\n\n")
            
            # And so on for other sections...
    
    def run_full_diagnostic(self):
        """Run complete diagnostic analysis"""
        print("\n" + "🔍"*30)
        print("ARCHER PROJECT DIAGNOSTIC ANALYSIS")
        print("🔍"*30 + "\n")
        
        self.analyze_gui_versions()
        self.analyze_backend_versions()
        self.analyze_virtual_environments()
        self.analyze_docker_configs()
        self.analyze_requirements_files()
        self.analyze_launch_scripts()
        self.build_import_graph()
        self.analyze_file_ages()
        self.generate_recommendations()
        
        print("\n" + "="*60)
        print("DIAGNOSTIC COMPLETE")
        print("="*60)
        
        self.save_report()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="ARCHER Project Diagnostic Tool")
    parser.add_argument("--project-root", default=".", help="Path to project root")
    parser.add_argument("--output", help="Output path for report")
    
    args = parser.parse_args()
    
    diagnostics = ARCHERDiagnostics(args.project_root)
    diagnostics.run_full_diagnostic()
    
    if args.output:
        diagnostics.save_report(args.output)


if __name__ == "__main__":
    main()
