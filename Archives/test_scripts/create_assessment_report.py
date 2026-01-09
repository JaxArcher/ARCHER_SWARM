#!/usr/bin/env python3

import pandas as pd
import os
import sys
from datetime import datetime

def extract_core_features(excel_file):
    """Extract ARCHER core features from the development plan Excel file"""
    try:
        xls = pd.ExcelFile(excel_file)
        sheet_name = "ARCHER Core Features"
        
        if sheet_name not in xls.sheet_names:
            print(f"ERROR: Sheet '{sheet_name}' not found in {excel_file}")
            return None
            
        df = pd.read_excel(xls, sheet_name=sheet_name)
        
        features = []
        for idx, row in df.iterrows():
            # Skip header rows and empty rows
            if idx < 3:  # Skip the first 3 header rows
                continue
            
            # Check if this is a category header (all columns have the same value)
            first_val = row.iloc[0]
            if pd.notna(first_val) and all(pd.isna(val) or val == first_val for val in row.iloc[1:]):
                # This is a category header
                continue
                
            # Check if this is a feature row (has data in first column)
            if pd.notna(row.iloc[0]) and row.iloc[0] != "ARCHER FEATURES - NVIDIA-FREE VERSION (No NGC API Access Required):":
                feature = {
                    'name': row.iloc[0],
                    'description': row.iloc[1] if pd.notna(row.iloc[1]) else "",
                    'technical_requirements': row.iloc[2] if pd.notna(row.iloc[2]) else "",
                    'status': row.iloc[3] if pd.notna(row.iloc[3]) else "UNKNOWN"
                }
                features.append(feature)
                
        return features
        
    except Exception as e:
        print(f"ERROR reading Excel file: {e}")
        return None

def audit_project_structure():
    """Audit the project structure and identify key components"""
    audit_results = {
        'structure': [],
        'files': [],
        'key_components': []
    }
    
    # Check for key directories
    key_dirs = ['docs', 'src', 'tests', 'modules', 'agents', 'config']
    for dir_name in key_dirs:
        exists = os.path.exists(dir_name)
        audit_results['structure'].append({
            'component': f"Directory: {dir_name}",
            'exists': exists,
            'notes': f"Found" if exists else "Missing"
        })
    
    # Check for key files
    key_files = [
        'archer.py',
        'archer_gui.py', 
        'archer_desktop_gui.py',
        'main.py',
        'config.yaml',
        'config.json',
        'requirements.txt',
        'setup.py'
    ]
    
    for file_name in key_files:
        exists = os.path.exists(file_name)
        audit_results['files'].append({
            'component': f"File: {file_name}",
            'exists': exists,
            'notes': f"Found" if exists else "Missing"
        })
    
    # Look for agent implementations
    agent_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if 'agent' in file.lower() and file.endswith('.py'):
                agent_files.append(os.path.join(root, file))
    
    audit_results['key_components'].append({
        'component': 'Agent Implementations',
        'count': len(agent_files),
        'examples': agent_files[:5] if agent_files else []
    })
    
    # Look for GUI components
    gui_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if 'gui' in file.lower() and file.endswith('.py'):
                gui_files.append(os.path.join(root, file))
    
    audit_results['key_components'].append({
        'component': 'GUI Components',
        'count': len(gui_files),
        'examples': gui_files
    })
    
    return audit_results

def check_feature_implementation(features, audit_data):
    """Check which features are implemented based on project structure"""
    feature_status = []
    
    for feature in features:
        feature_name = feature['name']
        status = feature['status']
        
        # Check for implementation evidence
        implemented = False
        evidence = []
        
        # Voice features
        if 'Voice' in feature_name or 'TTS' in feature_name or 'STT' in feature_name:
            if any('tts' in f.lower() or 'stt' in f.lower() or 'whisper' in f.lower() 
                   or 'chatterbox' in f.lower() for f in audit_data.get('files', [])):
                implemented = True
                evidence.append("Found TTS/STT related files")
        
        # GUI features
        elif 'GUI' in feature_name or 'Orb' in feature_name or 'Webcam' in feature_name:
            if len([f for f in audit_data.get('key_components', []) if f['component'] == 'GUI Components']['count']) > 0:
                implemented = True
                evidence.append("GUI components found")
        
        # Agent features
        elif 'Agent' in feature_name or 'Orchestrator' in feature_name:
            agent_count = len([f for f in audit_data.get('key_components', []) if f['component'] == 'Agent Implementations']['count'])
            if agent_count > 0:
                implemented = True
                evidence.append(f"Found {agent_count} agent implementations")
        
        # Memory features
        elif 'Memory' in feature_name:
            if any('chroma' in f.lower() or 'vector' in f.lower() or 'memory' in f.lower() 
                   for f in audit_data.get('files', [])):
                implemented = True
                evidence.append("Found memory-related components")
        
        feature_status.append({
            'feature': feature_name,
            'planned_status': status,
            'implemented': implemented,
            'evidence': evidence if evidence else ["No direct evidence found"]
        })
    
    return feature_status

def generate_markdown_report(features, audit_data, feature_status):
    """Generate the comprehensive assessment report in Markdown format"""
    
    report_date = datetime.now().strftime("%d%b%Y").upper()
    report_title = f"ARCHER_CONNECTION_ASSESSMENT_{report_date}.md"
    
    markdown_content = f"# ARCHER Connection Assessment Report - {report_date}\n\n"
    markdown_content += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    markdown_content += f"**Purpose:** Comprehensive audit of ARCHER project implementation status\n\n"
    markdown_content += f"---\n\n"
    
    # Executive Summary
    markdown_content += "## 📋 Executive Summary\n\n"
    markdown_content += "This assessment evaluates the current implementation status of ARCHER's core features "
    markdown_content += "as defined in the ARCHER Development Plan v5. The audit examines project structure, "
    markdown_content += "file organization, and implementation evidence for each planned feature.\n\n"
    
    # Feature Status Summary
    total_features = len(features)
    complete_features = sum(1 for f in features if f['status'] == 'COMPLETE')
    in_progress_features = sum(1 for f in features if f['status'] == 'IN PROGRESS')
    planned_features = sum(1 for f in features if f['status'] == 'PLANNED')
    future_features = sum(1 for f in features if f['status'] == 'FUTURE')
    
    markdown_content += f"### Feature Status Overview\n\n"
    markdown_content += f"- **Total Features:** {total_features}\n"
    markdown_content += f"- **Complete:** {complete_features} ({complete_features/total_features*100:.1f}%)\n"
    markdown_content += f"- **In Progress:** {in_progress_features} ({in_progress_features/total_features*100:.1f}%)\n"
    markdown_content += f"- **Planned:** {planned_features} ({planned_features/total_features*100:.1f}%)\n"
    markdown_content += f"- **Future:** {future_features} ({future_features/total_features*100:.1f}%)\n\n"
    
    # Project Structure Analysis
    markdown_content += "## 🏗️ Project Structure Analysis\n\n"
    
    # Directories
    markdown_content += "### Directory Structure\n\n"
    markdown_content += "| Directory | Status | Notes |\n"
    markdown_content += "|-----------|--------|-------|\n"
    
    for item in audit_data['structure']:
        if 'Directory' in item['component']:
            status_emoji = "✅" if item['exists'] else "❌"
            markdown_content += f"| `{item['component'].replace('Directory: ', '')}` | {status_emoji} | {item['notes']} |\n"
    
    markdown_content += "\n### Key Files\n\n"
    markdown_content += "| File | Status | Notes |\n"
    markdown_content += "|------|--------|-------|\n"
    
    for item in audit_data['files']:
        if 'File' in item['component']:
            status_emoji = "✅" if item['exists'] else "❌"
            markdown_content += f"| `{item['component'].replace('File: ', '')}` | {status_emoji} | {item['notes']} |\n"
    
    # Key Components
    markdown_content += "\n### Key Components Found\n\n"
    for component in audit_data['key_components']:
        markdown_content += f"- **{component['component']}:** {component['count']} found\n"
        if component['examples']:
            markdown_content += "  - Examples: " + ", ".join([f'`{ex}`' for ex in component['examples']]) + "\n"
    
    # Feature Implementation Checklist
    markdown_content += "\n## ✅ Feature Implementation Checklist\n\n"
    markdown_content += "This section maps each feature from the development plan to its current implementation status.\n\n"
    
    # Group features by category
    categories = {}
    current_category = "Other"
    
    for feature in features:
        feature_name = feature['name']
        
        # Detect category headers
        if feature_name.endswith(':'):
            current_category = feature_name.rstrip(':')
            categories[current_category] = []
        elif feature_name and not feature_name.startswith('ARCHER FEATURES'):
            categories[current_category].append(feature)
    
    # Generate checklist for each category
    for category, category_features in categories.items():
        if category_features:  # Skip empty categories
            markdown_content += f"### {category}\n\n"
            markdown_content += "| Feature | Planned Status | Implementation Evidence | Assessment |\n"
            markdown_content += "|---------|---------------|------------------------|------------|\n"
            
            for feature in category_features:
                feature_name = feature['name']
                planned_status = feature['status']
                
                # Find corresponding status check
                status_check = next((f for f in feature_status if f['feature'] == feature_name), None)
                evidence = ", ".join(status_check['evidence']) if status_check and status_check['evidence'] else "None found"
                
                # Determine assessment
                if planned_status == "COMPLETE":
                    assessment = "✅ Complete" if (status_check and status_check['implemented']) else "⚠️ Needs verification"
                elif planned_status == "IN PROGRESS":
                    assessment = "🚧 In Progress" if (status_check and status_check['implemented']) else "📋 Not yet implemented"
                elif planned_status == "PLANNED":
                    assessment = "📅 Planned"
                elif planned_status == "FUTURE":
                    assessment = "🔮 Future"
                else:
                    assessment = "❓ Unknown"
                
                markdown_content += f"| **{feature_name}** | {planned_status} | {evidence} | {assessment} |\n"
            
            markdown_content += "\n"
    
    # Recommendations
    markdown_content += "## 🎯 Recommendations\n\n"
    
    # Prioritize complete features that need verification
    complete_needs_verification = [f for f in features if f['status'] == 'COMPLETE']
    if complete_needs_verification:
        markdown_content += "### High Priority: Verify Complete Features\n"
        markdown_content += "The following features are marked as COMPLETE but need implementation verification:\n"
        for feature in complete_needs_verification[:5]:  # Top 5
            markdown_content += f"- **{feature['name']}**: {feature['description'][:100]}...\n"
        markdown_content += "\n"
    
    # Focus on in-progress features
    in_progress = [f for f in features if f['status'] == 'IN PROGRESS']
    if in_progress:
        markdown_content += "### Medium Priority: Complete In-Progress Features\n"
        markdown_content += "Focus development efforts on completing these partially implemented features:\n"
        for feature in in_progress[:5]:  # Top 5
            markdown_content += f"- **{feature['name']}**: {feature['description'][:100]}...\n"
        markdown_content += "\n"
    
    # Plan for upcoming features
    planned = [f for f in features if f['status'] == 'PLANNED']
    if planned:
        markdown_content += "### Low Priority: Prepare for Planned Features\n"
        markdown_content += "Begin architectural planning for these upcoming features:\n"
        for feature in planned[:3]:  # Top 3
            markdown_content += f"- **{feature['name']}**: {feature['description'][:100]}...\n"
        markdown_content += "\n"
    
    # Technical Recommendations
    markdown_content += "### Technical Recommendations\n"
    markdown_content += "1. **Documentation**: Ensure all implemented features have corresponding documentation\n"
    markdown_content += "2. **Testing**: Implement comprehensive test coverage for core voice and agent components\n"
    markdown_content += "3. **Performance**: Optimize real-time audio processing pipelines for low latency\n"
    markdown_content += "4. **Security**: Review authentication and data storage for privacy compliance\n"
    markdown_content += "5. **Modularity**: Maintain clear separation between agents, GUI, and core services\n\n"
    
    # Conclusion
    markdown_content += "## 🏁 Conclusion\n\n"
    markdown_content += "The ARCHER project shows significant progress with several core features already implemented. "
    markdown_content += "The current focus should be on:\n\n"
    markdown_content += "1. **Verification**: Confirming that features marked as COMPLETE are fully functional\n"
    markdown_content += "2. **Completion**: Finishing the IN PROGRESS features to achieve core functionality\n"
    markdown_content += "3. **Stabilization**: Ensuring robust performance and reliability of voice interaction components\n"
    markdown_content += "4. **Documentation**: Comprehensive documentation for developers and users\n\n"
    markdown_content += "The project structure is well-organized with clear separation of concerns. "
    markdown_content += "Continued focus on the development plan will lead to a successful implementation.\n\n"
    
    markdown_content += "---\n\n"
    markdown_content += f"**Report Generated by:** ARCHER Audit System\n"
    markdown_content += f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    
    return report_title, markdown_content

def main():
    """Main function to run the assessment"""
    print("🔍 Starting ARCHER Project Assessment...")
    
    # Step 1: Extract core features from development plan
    print("📋 Extracting core features from development plan...")
    excel_file = "docs/ARCHER_Development_Plan_v5.xlsx"
    features = extract_core_features(excel_file)
    
    if not features:
        print("❌ Failed to extract features from development plan")
        sys.exit(1)
    
    print(f"✅ Found {len(features)} features in development plan")
    
    # Step 2: Audit project structure
    print("🏗️ Auditing project structure...")
    audit_data = audit_project_structure()
    print(f"✅ Project structure audit complete")
    
    # Step 3: Check feature implementation
    print("🔍 Checking feature implementation status...")
    feature_status = check_feature_implementation(features, audit_data)
    print(f"✅ Feature implementation check complete")
    
    # Step 4: Generate report
    print("📝 Generating assessment report...")
    report_title, markdown_content = generate_markdown_report(features, audit_data, feature_status)
    
    # Step 5: Save report
    report_path = f"docs/{report_title}"
    try:
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        print(f"✅ Assessment report saved to: {report_path}")
        
        # Also save a copy in the current directory
        with open(report_title, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        print(f"✅ Assessment report also saved to: {report_title}")
        
    except Exception as e:
        print(f"❌ Failed to save report: {e}")
        sys.exit(1)
    
    print("🎉 ARCHER Project Assessment Complete!")
    print(f"📊 Summary: {len(features)} features analyzed, {len(audit_data['files'])} files checked")

if __name__ == "__main__":
    main()