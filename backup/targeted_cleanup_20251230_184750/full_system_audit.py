#!/usr/bin/env python3
"""
COMPREHENSIVE ARCHER SYSTEM AUDIT
Complete review of all aspects of the ARCHER system
"""

import os
import ast
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

class ARCHERAudit:
    """Comprehensive audit of ARCHER system"""
    
    def __init__(self):
        self.issues = []
        self.warnings = []
        self.findings = []
    
    def audit_file(self, filepath):
        """Audit a single Python file"""
        result = {
            'file': filepath,
            'errors': [],
            'warnings': [],
            'metrics': {}
        }
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                result['metrics']['lines'] = len(content.splitlines())
                result['metrics']['size'] = len(content)
            
            # Syntax check
            try:
                tree = ast.parse(content)
                result['syntax_ok'] = True
            except SyntaxError as e:
                result['syntax_ok'] = False
                result['errors'].append(f'Syntax error: {e}')
            
            # Import analysis
            try:
                tree = ast.parse(content)
                imports = [node for node in ast.walk(tree) if isinstance(node, ast.Import)]
                result['imports'] = len(imports)
            except:
                result['imports'] = 0
            
            # Function analysis
            try:
                tree = ast.parse(content)
                functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
                result['functions'] = len(functions)
            except:
                result['functions'] = 0
            
            # Class analysis
            try:
                tree = ast.parse(content)
                classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
                result['classes'] = len(classes)
            except:
                result['classes'] = 0
            
            return result
            
        except Exception as e:
            result['errors'].append(f'File error: {e}')
            return result
    
    def audit_directory(self, directory):
        """Audit all Python files in directory"""
        results = []
        
        for root, dirs, files in os.walk(directory):
            # Skip __pycache__ and hidden directories
            if '__pycache__' in root or '.git' in root:
                continue
            
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    results.append(self.audit_file(filepath))
        
        return results
    
    def analyze_results(self, results):
        """Analyze audit results"""
        total_files = len(results)
        files_with_errors = sum(1 for r in results if r.get('errors'))
        files_with_syntax_errors = sum(1 for r in results if not r.get('syntax_ok', True))
        
        total_imports = sum(r.get('imports', 0) for r in results)
        total_functions = sum(r.get('functions', 0) for r in results)
        total_classes = sum(r.get('classes', 0) for r in results)
        total_lines = sum(r.get('metrics', {}).get('lines', 0) for r in results)
        
        return {
            'total_files': total_files,
            'files_with_errors': files_with_errors,
            'files_with_syntax_errors': files_with_syntax_errors,
            'total_imports': total_imports,
            'total_functions': total_functions,
            'total_classes': total_classes,
            'total_lines': total_lines,
            'avg_functions_per_file': total_functions / total_files if total_files else 0,
            'avg_classes_per_file': total_classes / total_files if total_files else 0,
            'avg_lines_per_file': total_lines / total_files if total_files else 0
        }
    
    def run_full_audit(self):
        """Run complete ARCHER system audit"""
        logger.info("Starting comprehensive ARCHER audit...")
        
        # Audit src directory
        src_results = self.audit_directory('src')
        
        # Analyze results
        stats = self.analyze_results(src_results)
        
        # Report findings
        logger.info(f"Audited {stats['total_files']} Python files")
        logger.info(f"Found {stats['files_with_errors']} files with errors")
        logger.info(f"Found {stats['files_with_syntax_errors']} files with syntax errors")
        logger.info(f"Total: {stats['total_imports']} imports, {stats['total_functions']} functions, {stats['total_classes']} classes")
        logger.info(f"Average: {stats['avg_functions_per_file']:.1f} functions/file, {stats['avg_lines_per_file']:.1f} lines/file")
        
        # Check for specific issues
        self._check_for_issues(src_results)
        
        return stats
    
    def _check_for_issues(self, results):
        """Check for specific issues"""
        for result in results:
            if result.get('errors'):
                for error in result['errors']:
                    logger.warning(f"Issue in {result['file']}: {error}")
                    self.issues.append((result['file'], error))
            
            # Check for missing threading in main.py
            if 'main.py' in result['file']:
                if 'threading' not in result.get('content', ''):
                    self.warnings.append(('main.py', 'Threading not implemented'))
            
            # Check for proper error handling
            if result.get('functions', 0) > 0:
                # Check for try/except in functions
                try:
                    with open(result['file'], 'r') as f:
                        content = f.read()
                        if 'try:' not in content and 'except' not in content:
                            self.warnings.append((result['file'], 'Missing error handling'))
                except:
                    pass

if __name__ == "__main__":
    audit = ARCHERAudit()
    stats = audit.run_full_audit()
    
    if audit.issues:
        logger.warning(f"Found {len(audit.issues)} issues that need attention")
    if audit.warnings:
        logger.warning(f"Found {len(audit.warnings)} warnings")
    
    logger.info("Audit complete!")
