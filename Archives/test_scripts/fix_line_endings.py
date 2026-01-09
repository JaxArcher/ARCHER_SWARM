#!/usr/bin/env python3
"""
ARCHER Line Ending Normalization Script

This script normalizes line endings in the ARCHER project to resolve
LF vs CRLF conflicts between Windows and Linux environments.

Usage:
    python fix_line_endings.py
    
This will:
1. Convert all Python files to LF line endings
2. Convert all text files to LF line endings  
3. Preserve CRLF for Windows-specific files (PowerShell, batch)
4. Skip binary files
"""

import os
import sys
from pathlib import Path
import subprocess

def normalize_line_endings():
    """Normalize line endings in the ARCHER project."""
    
    print("🔧 ARCHER Line Ending Normalization")
    print("=" * 50)
    
    # File patterns to process with LF endings
    lf_patterns = [
        "*.py", "*.sh", "*.yml", "*.yaml", "*.json", "*.md", "*.txt",
        "Dockerfile*", ".dockerignore", "*.cfg", "*.ini", "*.conf",
        "*.html", "*.css", "*.js", "*.ts", "*.sql", "*.csv"
    ]
    
    # File patterns to process with CRLF endings (Windows-specific)
    crlf_patterns = ["*.ps1", "*.bat", "*.sln", "*.csproj", "*.vcxproj"]
    
    # Binary file extensions to skip
    binary_extensions = {
        '.png', '.jpg', '.jpeg', '.gif', '.pdf', '.zip', '.tar', '.gz',
        '.rar', '.7z', '.exe', '.dll', '.so', '.a', '.o', '.pyc', '.pyd',
        '.class', '.jar', '.war', '.ear', '.dmg', '.iso', '.img', '.bin'
    }
    
    # Directories to skip
    skip_dirs = {
        '__pycache__', '.git', '.venv', 'venv', 'node_modules',
        '.vscode', '.idea', 'build', 'dist', 'output', 'logs'
    }
    
    processed_files = 0
    converted_files = 0
    skipped_files = 0
    
    # Walk through the project directory
    for root, dirs, files in os.walk("."):
        # Skip directories we don't want to process
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        
        for file in files:
            file_path = Path(root) / file
            file_ext = file_path.suffix.lower()
            
            # Skip binary files
            if file_ext in binary_extensions:
                skipped_files += 1
                continue
            
            # Skip hidden files and git-related files
            if file.startswith('.'):
                skipped_files += 1
                continue
            
            # Determine target line ending based on file type
            target_eol = "lf"  # Default to LF
            
            # Check if file should use CRLF
            if any(file.lower().endswith(pattern.lstrip('*')) for pattern in crlf_patterns):
                target_eol = "crlf"
            
            # Check if file should use LF
            elif any(file.lower().endswith(pattern.lstrip('*')) for pattern in lf_patterns):
                target_eol = "lf"
            else:
                # For other files, skip or use default
                skipped_files += 1
                continue
            
            # Check current line endings
            try:
                with open(file_path, 'rb') as f:
                    content = f.read()
                
                # Skip empty files
                if not content:
                    continue
                
                # Check if file contains CRLF
                has_crlf = b'\r\n' in content
                # Check if file contains LF
                has_lf = b'\n' in content and b'\r\n' not in content
                
                # Determine current line ending
                current_eol = "mixed" if (has_crlf and has_lf) else ("crlf" if has_crlf else ("lf" if has_lf else "none"))
                
                # Convert if needed
                if current_eol != target_eol:
                    # Convert line endings
                    if target_eol == "lf":
                        # Convert CRLF to LF
                        new_content = content.replace(b'\r\n', b'\n')
                    else:  # target_eol == "crlf"
                        # Convert LF to CRLF
                        new_content = content.replace(b'\n', b'\r\n')
                    
                    # Write back if content changed
                    if new_content != content:
                        with open(file_path, 'wb') as f:
                            f.write(new_content)
                        
                        print(f"✅ Converted {file_path} from {current_eol} to {target_eol}")
                        converted_files += 1
                    else:
                        print(f"ℹ️  No changes needed for {file_path}")
                else:
                    print(f"✅ Already correct: {file_path} ({current_eol})")
                
                processed_files += 1
                
            except (PermissionError, OSError) as e:
                print(f"⚠️  Skipped {file_path} (permission error): {e}")
                skipped_files += 1
            except Exception as e:
                print(f"❌ Error processing {file_path}: {e}")
                skipped_files += 1
    
    print("\n" + "=" * 50)
    print("📊 Summary:")
    print(f"   Files processed: {processed_files}")
    print(f"   Files converted: {converted_files}")
    print(f"   Files skipped: {skipped_files}")
    
    if converted_files > 0:
        print("\n💡 Recommendations:")
        print("   1. Commit the changes: git add . && git commit -m 'Normalize line endings'")
        print("   2. Configure git to respect .gitattributes: git config core.autocrlf input")
        print("   3. On Windows, you may want: git config core.autocrlf true")
        print("   4. On Linux/macOS, use: git config core.autocrlf input")
    else:
        print("\n✅ All files already have correct line endings!")
    
    return converted_files > 0

def configure_git():
    """Configure git to handle line endings properly."""
    print("\n🛠️  Configuring Git for line ending handling...")
    
    try:
        # Check current git config
        result = subprocess.run(['git', 'config', '--get', 'core.autocrlf'], 
                              capture_output=True, text=True)
        current_config = result.stdout.strip()
        
        print(f"   Current git config: core.autocrlf = {current_config if current_config else 'not set'}")
        
        # Recommend configuration based on platform
        if sys.platform.startswith('win'):
            print("   📋 Recommendation for Windows: git config core.autocrlf true")
            print("   This will convert LF to CRLF on checkout and CRLF to LF on commit")
        else:
            print("   📋 Recommendation for Linux/macOS: git config core.autocrlf input")
            print("   This will convert CRLF to LF on commit but not on checkout")
        
        # Show how to set it
        print("\n   To set the recommended configuration:")
        if sys.platform.startswith('win'):
            print("   git config --global core.autocrlf true")
        else:
            print("   git config --global core.autocrlf input")
        
        return True
        
    except Exception as e:
        print(f"   ⚠️  Could not check git config: {e}")
        return False

def main():
    """Main function."""
    print("🚀 Starting ARCHER Line Ending Normalization")
    print("This script helps resolve LF vs CRLF conflicts in cross-platform development\n")
    
    # Normalize line endings
    had_conversions = normalize_line_endings()
    
    # Configure git
    configure_git()
    
    print("\n🎉 Line ending normalization complete!")
    
    if had_conversions:
        print("\n📝 Next steps:")
        print("   1. Review the changes: git status")
        print("   2. Commit the normalized files: git add . && git commit -m 'Normalize line endings'")
        print("   3. Push to repository: git push")
        print("   4. Ensure all team members use the same git config")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())