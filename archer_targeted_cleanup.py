#!/usr/bin/env python3
"""
ARCHER Targeted Cleanup Script
Based on actual diagnostic report findings from December 30, 2025
Removes only confirmed safe items with automatic backup
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Tuple

class TargetedCleanup:
    def __init__(self, project_root: str, dry_run: bool = True):
        self.project_root = Path(project_root)
        self.dry_run = dry_run
        self.backup_dir = self.project_root / "backup" / f"targeted_cleanup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.removed = []
        self.archived = []
        self.errors = []
        self.space_saved = 0
        
    def get_target_items(self) -> dict:
        """Return items to remove based on diagnostic findings"""
        return {
            "temp_scripts": [
                "extract_module_05.py",
                "read_development_plan.py",
                "read_sheet5.py",
                "benchmark_performance.py",
                "comprehensive_audit.py",
                "full_system_audit.py",
                "minimal_check.py",
                "simple_system_check.py",
                "fix_torchaudio_compat.py",
            ],
            
            "test_files": [
                "test_agent_personalities.py",
                "test_rd_integration.py",
                "test_vision_modules.py",
            ],
            
            "log_files": [
                "gui_final.log",
                "gui_final2.log",
                "gui_final3.log",
                "gui_final4.log",
                "gui_debug.log",
                "gui_fixed.log",
                "gui_direct.log",
                "orb_gui.log",
                "gui_launch.log",
                "gui_manual.log",
                "gui_restart.log",
                "gui_start.log",
                "desktop_gui.log",
                "gui.log",
                "gui_test.log",
                "gui_testing.log",
                "gui_final_test.log",
                "debug_gui.txt",
            ],
            
            "old_scripts": [
                "start_gui.bat",
                "start_working_gui.bat",
            ],
            
            "docker_variants": [
                "docker-compose.prod.yml",
                "docker-compose.enhanced.yml",
            ],
            
            "build_artifacts": [
                "pytorch_build_env",
                "pytorch_source",
            ],
            
            "docs_to_archive": [
                "WINDOWS_COMPATIBILITY_ANALYSIS.md",
                "WINDOWS_CONVERSION_PLAN.md",
                "FILE_ORGANIZATION_GUIDE.md",
                "ARCHER_GUI_Testing_27DEC2025.md",
                "Dockerfile.backend",
                "Dockerfile.bark",
                "Dockerfile.coqui",
                "Dockerfile.coqui.optimized",
            ]
        }
    
    def calculate_size(self, path: Path) -> int:
        """Calculate size of file or directory in bytes"""
        if path.is_file():
            return path.stat().st_size
        elif path.is_dir():
            return sum(f.stat().st_size for f in path.rglob('*') if f.is_file())
        return 0
    
    def format_size(self, bytes: int) -> str:
        """Format bytes to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.1f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.1f} TB"
    
    def create_backup(self, items: List[Path]) -> bool:
        """Create backup of items before removal"""
        if self.dry_run:
            print("  [DRY RUN] Would create backup")
            return True
            
        try:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            
            for item in items:
                if not item.exists():
                    continue
                    
                rel_path = item.relative_to(self.project_root)
                backup_path = self.backup_dir / rel_path
                backup_path.parent.mkdir(parents=True, exist_ok=True)
                
                if item.is_file():
                    shutil.copy2(item, backup_path)
                elif item.is_dir():
                    shutil.copytree(item, backup_path, dirs_exist_ok=True)
            
            print(f"  ✓ Backup created: {self.backup_dir}")
            return True
        except Exception as e:
            print(f"  ✗ Backup failed: {e}")
            self.errors.append(f"Backup failed: {e}")
            return False
    
    def remove_items(self, items: List[str], category: str) -> Tuple[int, int]:
        """Remove items and return (count, size_saved)"""
        count = 0
        size = 0
        
        for item_name in items:
            item_path = self.project_root / item_name
            
            if not item_path.exists():
                continue
            
            item_size = self.calculate_size(item_path)
            
            if self.dry_run:
                print(f"  [DRY RUN] Would remove: {item_name} ({self.format_size(item_size)})")
                count += 1
                size += item_size
            else:
                try:
                    if item_path.is_file():
                        item_path.unlink()
                    elif item_path.is_dir():
                        shutil.rmtree(item_path)
                    
                    self.removed.append(item_name)
                    count += 1
                    size += item_size
                    print(f"  ✓ Removed: {item_name} ({self.format_size(item_size)})")
                except Exception as e:
                    print(f"  ✗ Failed to remove {item_name}: {e}")
                    self.errors.append(f"Failed to remove {item_name}: {e}")
        
        return count, size
    
    def archive_docs(self, items: List[str]) -> int:
        """Archive documentation instead of removing"""
        archive_dir = self.project_root / "docs" / "archives"
        count = 0
        
        if not self.dry_run:
            archive_dir.mkdir(parents=True, exist_ok=True)
        
        for item_name in items:
            item_path = self.project_root / item_name
            
            if not item_path.exists():
                continue
            
            dest = archive_dir / item_path.name
            
            if self.dry_run:
                print(f"  [DRY RUN] Would archive: {item_name}")
                count += 1
            else:
                try:
                    if item_path.is_file():
                        shutil.move(str(item_path), str(dest))
                    elif item_path.is_dir():
                        shutil.move(str(item_path), str(dest))
                    
                    self.archived.append(item_name)
                    count += 1
                    print(f"  ✓ Archived: {item_name}")
                except Exception as e:
                    print(f"  ✗ Failed to archive {item_name}: {e}")
                    self.errors.append(f"Failed to archive {item_name}: {e}")
        
        return count
    
    def execute(self):
        """Execute targeted cleanup"""
        print("="*70)
        print("ARCHER TARGETED CLEANUP")
        print("Based on Diagnostic Report Analysis")
        print("="*70)
        print(f"Mode: {'DRY RUN (no changes)' if self.dry_run else 'EXECUTION MODE'}")
        print(f"Project: {self.project_root}")
        print()
        
        targets = self.get_target_items()
        
        # Collect all items for backup
        all_items = []
        for category, items in targets.items():
            if category != "docs_to_archive":
                for item_name in items:
                    item_path = self.project_root / item_name
                    if item_path.exists():
                        all_items.append(item_path)
        
        # Create backup
        if not self.dry_run and all_items:
            print("\n📦 CREATING BACKUP...")
            if not self.create_backup(all_items):
                print("\n❌ Backup failed. Aborting cleanup.")
                return False
        
        # Phase 1: Remove temporary scripts
        print("\n" + "="*70)
        print("PHASE 1: REMOVING TEMPORARY UTILITY SCRIPTS")
        print("="*70)
        count, size = self.remove_items(targets["temp_scripts"], "Temp Scripts")
        self.space_saved += size
        print(f"  Summary: {count} files, {self.format_size(size)} freed")
        
        # Phase 2: Remove test files
        print("\n" + "="*70)
        print("PHASE 2: REMOVING TEST FILES")
        print("="*70)
        count, size = self.remove_items(targets["test_files"], "Test Files")
        self.space_saved += size
        print(f"  Summary: {count} files, {self.format_size(size)} freed")
        
        # Phase 3: Remove log files
        print("\n" + "="*70)
        print("PHASE 3: REMOVING OLD LOG FILES")
        print("="*70)
        count, size = self.remove_items(targets["log_files"], "Log Files")
        self.space_saved += size
        print(f"  Summary: {count} files, {self.format_size(size)} freed")
        
        # Phase 4: Remove old scripts
        print("\n" + "="*70)
        print("PHASE 4: REMOVING OLD LAUNCH SCRIPTS")
        print("="*70)
        count, size = self.remove_items(targets["old_scripts"], "Old Scripts")
        self.space_saved += size
        print(f"  Summary: {count} files, {self.format_size(size)} freed")
        
        # Phase 5: Remove Docker variants
        print("\n" + "="*70)
        print("PHASE 5: REMOVING OLD DOCKER VARIANTS")
        print("="*70)
        count, size = self.remove_items(targets["docker_variants"], "Docker Variants")
        self.space_saved += size
        print(f"  Summary: {count} files, {self.format_size(size)} freed")
        
        # Phase 6: Remove build artifacts (BIG SAVINGS!)
        print("\n" + "="*70)
        print("PHASE 6: REMOVING BUILD ARTIFACTS (LARGE)")
        print("="*70)
        print("  ⚠️  This will remove pytorch_build_env (~5.2 GB) and pytorch_source (~100 MB)")
        count, size = self.remove_items(targets["build_artifacts"], "Build Artifacts")
        self.space_saved += size
        print(f"  Summary: {count} folders, {self.format_size(size)} freed")
        
        # Phase 7: Archive documentation
        print("\n" + "="*70)
        print("PHASE 7: ARCHIVING OLD DOCUMENTATION")
        print("="*70)
        count = self.archive_docs(targets["docs_to_archive"])
        print(f"  Summary: {count} files archived to docs/archives/")
        
        # Generate report
        self.generate_report()
        
        return len(self.errors) == 0
    
    def generate_report(self):
        """Generate cleanup report"""
        print("\n" + "="*70)
        print("CLEANUP SUMMARY")
        print("="*70)
        
        print(f"\n📊 Statistics:")
        print(f"  Files Removed: {len(self.removed)}")
        print(f"  Files Archived: {len(self.archived)}")
        print(f"  Disk Space Freed: {self.format_size(self.space_saved)}")
        print(f"  Errors: {len(self.errors)}")
        
        if self.errors:
            print(f"\n❌ Errors Encountered:")
            for error in self.errors:
                print(f"  - {error}")
        
        if not self.dry_run:
            # Save detailed report
            report_path = self.project_root / f"cleanup_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            report = f"""ARCHER TARGETED CLEANUP REPORT
Generated: {datetime.now().isoformat()}

=== SUMMARY ===
Files Removed: {len(self.removed)}
Files Archived: {len(self.archived)}
Disk Space Freed: {self.format_size(self.space_saved)}
Errors: {len(self.errors)}

=== REMOVED FILES ===
{chr(10).join(self.removed) if self.removed else 'None'}

=== ARCHIVED FILES ===
{chr(10).join(self.archived) if self.archived else 'None'}

=== ERRORS ===
{chr(10).join(self.errors) if self.errors else 'None'}

=== BACKUP LOCATION ===
{self.backup_dir}
"""
            
            report_path.write_text(report)
            print(f"\n✅ Detailed report saved to: {report_path}")
        
        print("\n" + "="*70)
        if self.dry_run:
            print("DRY RUN COMPLETE - No changes were made")
            print("Run with --execute to apply these changes")
        else:
            print("CLEANUP COMPLETE")
            print(f"Backup location: {self.backup_dir}")
        print("="*70)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="ARCHER Targeted Cleanup - Based on Diagnostic Report",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry run (preview only)
  python archer_targeted_cleanup.py --project-root .
  
  # Execute cleanup
  python archer_targeted_cleanup.py --project-root . --execute
  
This script removes:
  - Temporary utility scripts (9 files)
  - Test files (3 files)
  - Old log files (20+ files)
  - Old launch scripts (2 files)
  - Old Docker variants (2 files)
  - Build artifacts (2 folders, ~5.3 GB!)
  
And archives:
  - Old documentation (7 files)
  
Expected disk space savings: ~5.3 GB
        """
    )
    parser.add_argument("--project-root", default=".", help="Path to ARCHER project root")
    parser.add_argument("--execute", action="store_true", help="Execute cleanup (default is dry run)")
    
    args = parser.parse_args()
    
    # Confirmation for execution
    if args.execute:
        print("\n" + "!"*70)
        print("WARNING: You are about to execute cleanup in LIVE mode!")
        print("This will:")
        print("  - Remove ~40 files")
        print("  - Remove ~5.3 GB of build artifacts")
        print("  - Archive 7 documentation files")
        print("  - Create automatic backup before any changes")
        print("!"*70)
        print("\nFiles to be removed:")
        print("  ✓ Temporary utility scripts")
        print("  ✓ Test files")
        print("  ✓ Old log files")
        print("  ✓ Old launch scripts")
        print("  ✓ Old Docker variants")
        print("  ✓ pytorch_build_env (5.2 GB)")
        print("  ✓ pytorch_source (100 MB)")
        print()
        response = input("Type 'YES' to continue: ")
        if response != "YES":
            print("Cleanup cancelled.")
            return 0
    
    # Execute cleanup
    cleanup = TargetedCleanup(
        project_root=args.project_root,
        dry_run=not args.execute
    )
    
    success = cleanup.execute()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
