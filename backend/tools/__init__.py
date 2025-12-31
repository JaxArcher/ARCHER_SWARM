"""Tools registry for ARCHER system.

This module serves as the central registry for all available tools in the system.
New tools should be imported here and added to the AVAILABLE_TOOLS dictionary.
"""

from .tool_template import ToolTemplate
from .test_tool import TestTool
from .data_processor import DataProcessor

# Tool registry - add new tools here
AVAILABLE_TOOLS = {
    'tool_template': ToolTemplate,  # Example template tool
    'data_processor': DataProcessor,  # Data processing tool
    'test_tool': TestTool,
    # Add new tools below:
    # 'tool_name': ToolClass,
}


def get_available_tools() -> dict:
    """Get dictionary of all available tools.
    
    Returns:
        Dictionary mapping tool names to tool classes
    """
    return AVAILABLE_TOOLS


def get_tool(tool_name: str):
    """Get a specific tool by name.
    
    Args:
        tool_name: Name of the tool to retrieve
        
    Returns:
        Tool class if found, None otherwise
    """
    return AVAILABLE_TOOLS.get(tool_name)