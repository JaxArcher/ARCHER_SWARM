#!/usr/bin/env python3
"""Tool creation script for ARCHER system.

This script helps create new tools by generating a template file
and updating the tools registry.
"""

import os
import sys
from datetime import datetime
import argparse

# Add backend to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import AVAILABLE_TOOLS


def create_new_tool(tool_name: str, description: str = "", overwrite: bool = False):
    """Create a new tool file from template.
    
    Args:
        tool_name: Name of the new tool (will be used for filename and class name)
        description: Brief description of what the tool does
        overwrite: Whether to overwrite existing file if it exists
        
    Returns:
        True if successful, False otherwise
    """
    # Validate tool name
    if not tool_name.isidentifier():
        print(f"Error: '{tool_name}' is not a valid Python identifier")
        return False
    
    if tool_name.lower() in [t.lower() for t in AVAILABLE_TOOLS.keys()]:
        print(f"Error: Tool '{tool_name}' already exists in registry")
        return False
    
    # Create class name (PascalCase)
    class_name = tool_name.replace('_', ' ').title().replace(' ', '')
    
    # Create filename
    filename = f"{tool_name}.py"
    filepath = os.path.join(os.path.dirname(__file__), filename)
    
    # Check if file exists
    if os.path.exists(filepath) and not overwrite:
        print(f"Error: File '{filename}' already exists. Use --overwrite to replace it.")
        return False
    
    # Generate template content
    template_content = f'''from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class {class_name}:
    """{description}
    
    {class_name} tool for ARCHER system.
    """
    
    def __init__(self):
        """Initialize {tool_name} resources"""
        # Initialize any resources your tool needs here
        pass
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Main tool execution method.
        
        Args:
            params: Dictionary containing input parameters for the tool
            
        Returns:
            Dictionary with 'success' boolean and either 'result' or 'error'
        """
        try:
            # Implement your tool logic here
            # Example:
            # result = some_operation(params['input'])
            result = f"{tool_name} executed with params: {{params}}"
            
            return {{'success': True, 'result': result}}
        except Exception as e:
            logger.error(f'{tool_name} error: {{e}}')
            return {{'success': False, 'error': str(e)}}
'''
    
    # Write the file
    try:
        with open(filepath, 'w') as f:
            f.write(template_content)
        print(f"Successfully created tool: {filename}")
        print(f"Class name: {class_name}")
        print(f"Next steps:")
        print(f"1. Implement the execute() method in {filename}")
        print(f"2. Add the tool to backend/tools/__init__.py registry")
        print(f"3. Test the tool thoroughly")
        return True
    except Exception as e:
        print(f"Error creating tool file: {e}")
        return False


def update_registry(tool_name: str, class_name: str):
    """Update the tools registry with the new tool."""
    registry_file = os.path.join(os.path.dirname(__file__), '__init__.py')
    
    try:
        with open(registry_file, 'r') as f:
            content = f.read()
        
        # Add import statement
        import_line = f"from .{tool_name} import {class_name}\n"
        if import_line not in content:
            # Find the last import line and add after it
            import_section_end = content.rfind('from .')
            if import_section_end == -1:
                import_section_end = content.find('# Tool registry')
            
            new_content = content[:import_section_end] + import_line + content[import_section_end:]
            content = new_content
        
        # Add to registry
        registry_line = f"    '{tool_name}': {class_name},"
        if registry_line not in content:
            # Find the registry section and add before the comment
            registry_end = content.find("    # Add new tools below:")
            if registry_end == -1:
                registry_end = content.rfind('}')
            
            new_content = content[:registry_end] + f"    '{tool_name}': {class_name},\n" + content[registry_end:]
            content = new_content
        
        with open(registry_file, 'w') as f:
            f.write(content)
        
        print(f"Updated tools registry with '{tool_name}': {class_name}")
        return True
        
    except Exception as e:
        print(f"Error updating registry: {e}")
        return False


def main():
    """Main entry point for tool creation."""
    parser = argparse.ArgumentParser(description='Create a new ARCHER tool')
    parser.add_argument('tool_name', help='Name of the new tool (snake_case)')
    parser.add_argument('-d', '--description', help='Description of what the tool does', default='')
    parser.add_argument('-o', '--overwrite', action='store_true', help='Overwrite existing file if it exists')
    parser.add_argument('-r', '--registry', action='store_true', help='Also update the tools registry')
    
    args = parser.parse_args()
    
    print(f"Creating new ARCHER tool: {args.tool_name}")
    
    success = create_new_tool(args.tool_name, args.description, args.overwrite)
    
    if success and args.registry:
        class_name = args.tool_name.replace('_', ' ').title().replace(' ', '')
        update_registry(args.tool_name, class_name)


if __name__ == '__main__':
    main()