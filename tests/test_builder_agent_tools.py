"""Test suite for Builder Agent tools and R&D integration system.

This test suite covers:
- Tool creation and registration
- Tool execution and error handling
- R&D integration pipeline functionality
- Code quality standards compliance
"""

import os
import sys
import json
import tempfile
import shutil
from pathlib import Path

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

import pytest
from tools import AVAILABLE_TOOLS, get_available_tools, get_tool
from tools.tool_template import ToolTemplate
from tools.data_processor import DataProcessor
from tools.test_tool import TestTool
from rd_integration import RDIIntegration


class TestToolRegistry:
    """Test the tools registry functionality."""
    
    def test_available_tools_loaded(self):
        """Test that tools are properly loaded in the registry."""
        tools = get_available_tools()
        
        # Check that expected tools are available
        assert 'tool_template' in tools
        assert 'data_processor' in tools
        assert 'test_tool' in tools
        
        # Check that we can get tool classes
        assert tools['tool_template'] == ToolTemplate
        assert tools['data_processor'] == DataProcessor
        assert tools['test_tool'] == TestTool
    
    def test_get_tool_function(self):
        """Test the get_tool function."""
        # Test getting existing tool
        tool_class = get_tool('data_processor')
        assert tool_class == DataProcessor
        
        # Test getting non-existent tool
        tool_class = get_tool('non_existent_tool')
        assert tool_class is None


class TestToolTemplate:
    """Test the tool template functionality."""
    
    def test_tool_template_initialization(self):
        """Test that tool template initializes correctly."""
        tool = ToolTemplate()
        assert tool is not None
    
    def test_tool_template_execution(self):
        """Test tool template execution."""
        tool = ToolTemplate()
        
        # Test with sample parameters
        params = {'test': 'value', 'number': 42}
        result = tool.execute(params)
        
        # Check result structure
        assert 'success' in result
        assert result['success'] is True
        assert 'result' in result
        assert isinstance(result['result'], str)
    
    def test_tool_template_error_handling(self):
        """Test tool template error handling."""
        tool = ToolTemplate()
        
        # Test with parameters that might cause issues
        params = {'problematic': None}
        result = tool.execute(params)
        
        # Should still succeed with basic template
        assert result['success'] is True


class TestDataProcessor:
    """Test the data processor tool."""
    
    def test_data_processor_initialization(self):
        """Test data processor initialization."""
        processor = DataProcessor()
        assert processor is not None
        assert processor.processed_count == 0
    
    def test_json_validation(self):
        """Test JSON validation functionality."""
        processor = DataProcessor()
        
        # Test valid JSON string
        params = {
            'data': '{"name": "test", "value": 42}',
            'operation': 'validate_json'
        }
        result = processor.execute(params)
        
        assert result['success'] is True
        assert result['result']['valid'] is True
        assert result['result']['parsed_data']['name'] == 'test'
        assert result['processed_count'] == 1
    
    def test_json_validation_invalid(self):
        """Test JSON validation with invalid JSON."""
        processor = DataProcessor()
        
        # Test invalid JSON string
        params = {
            'data': '{"name": "test", "value": 42',  # Missing closing brace
            'operation': 'validate_json'
        }
        result = processor.execute(params)
        
        assert result['success'] is True
        assert result['result']['valid'] is False
        assert 'error' in result['result']
    
    def test_text_cleaning(self):
        """Test text cleaning functionality."""
        processor = DataProcessor()
        
        # Test text cleaning
        params = {
            'data': '  Hello   World  \n  ',
            'operation': 'clean_text'
        }
        result = processor.execute(params)
        
        assert result['success'] is True
        assert result['result'] == 'Hello World'
    
    def test_data_normalization(self):
        """Test data normalization."""
        processor = DataProcessor()
        
        # Test dictionary normalization
        params = {
            'data': {'  Name  ': 'Test', '  Value  ': 42},
            'operation': 'normalize'
        }
        result = processor.execute(params)
        
        assert result['success'] is True
        assert result['result']['name'] == 'Test'
        assert result['result']['value'] == 42
    
    def test_unknown_operation(self):
        """Test handling of unknown operations."""
        processor = DataProcessor()
        
        params = {
            'data': 'test',
            'operation': 'unknown_operation'
        }
        result = processor.execute(params)
        
        assert result['success'] is False
        assert 'error' in result
        assert 'Unknown operation' in result['error']


class TestRDIIntegration:
    """Test the R&D Integration pipeline."""
    
    def setup_method(self):
        """Set up test environment."""
        self.rd_manager = RDIIntegration()
        
        # Create temporary directories for testing
        self.temp_dir = tempfile.mkdtemp()
        self.rd_manager.discovery_dir = os.path.join(self.temp_dir, 'discoveries')
        self.rd_manager.integration_plans_dir = os.path.join(self.temp_dir, 'integration_plans')
        
        os.makedirs(self.rd_manager.discovery_dir, exist_ok=True)
        os.makedirs(self.rd_manager.integration_plans_dir, exist_ok=True)
    
    def teardown_method(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir)
    
    def test_discovery_report_creation(self):
        """Test discovery report creation."""
        discovery_data = {
            'discovery_name': 'Test Model',
            'discovery_type': 'AI Model',
            'description': 'A test model for validation',
            'potential_benefits': ['Faster processing'],
            'compatibility_analysis': 'Highly compatible'
        }
        
        success = self.rd_manager.create_discovery_report(discovery_data)
        assert success is True
        
        # Check that file was created
        files = os.listdir(self.rd_manager.discovery_dir)
        assert len(files) == 1
        assert files[0].endswith('_discovery.md')
    
    def test_discovery_report_missing_fields(self):
        """Test discovery report with missing required fields."""
        discovery_data = {
            'discovery_name': 'Test Model',
            # Missing discovery_type and description
        }
        
        success = self.rd_manager.create_discovery_report(discovery_data)
        assert success is False
    
    def test_discovery_evaluation(self):
        """Test discovery evaluation."""
        # Create a test discovery file
        test_file = os.path.join(self.rd_manager.discovery_dir, 'test_discovery.md')
        with open(test_file, 'w') as f:
            f.write('# Test Discovery\n\nThis is a test discovery with VRAM requirements.\n\n')
        
        evaluation = self.rd_manager.evaluate_discovery(test_file)
        
        assert 'integration_recommended' in evaluation
        assert 'evaluation_notes' in evaluation
        assert 'estimated_effort' in evaluation
        assert 'risk_assessment' in evaluation
        assert 'recommended_next_steps' in evaluation
        
        # Check that VRAM was detected
        notes = [note.lower() for note in evaluation['evaluation_notes']]
        vram_notes = [note for note in notes if 'vram' in note]
        assert len(vram_notes) > 0
    
    def test_integration_plan_creation(self):
        """Test integration plan creation."""
        # Create a test discovery file
        test_file = os.path.join(self.rd_manager.discovery_dir, 'test_discovery.md')
        with open(test_file, 'w') as f:
            f.write('# Test Discovery\n\nTest content.\n\n')
        
        # Create evaluation results
        evaluation = {
            'integration_recommended': True,
            'evaluation_notes': ['Test note'],
            'estimated_effort': 'Low',
            'risk_assessment': 'Low',
            'recommended_next_steps': ['Test step']
        }
        
        success = self.rd_manager.create_integration_plan(test_file, evaluation)
        assert success is True
        
        # Check that file was created
        files = os.listdir(self.rd_manager.integration_plans_dir)
        assert len(files) == 1
        assert files[0].endswith('_integration_plan.md')
    
    def test_integration_testing(self):
        """Test integration testing functionality."""
        test_results = self.rd_manager.test_integration('test_plan.md', 'isolated')
        
        assert 'test_environment' in test_results
        assert 'tests_passed' in test_results
        assert 'tests_failed' in test_results
        assert 'overall_status' in test_results
        assert test_results['test_environment'] == 'isolated'
    
    def test_approval_request(self):
        """Test approval request functionality."""
        approval_dir = os.path.join(self.temp_dir, 'approvals')
        os.makedirs(approval_dir, exist_ok=True)
        
        # Temporarily override approval directory
        original_approval_dir = None
        if hasattr(self.rd_manager, 'approval_dir'):
            original_approval_dir = self.rd_manager.approval_dir
        
        # Monkey patch the approval directory
        import backend.rd_integration
        original_makedirs = os.makedirs
        
        def mock_makedirs(path, exist_ok=True):
            if 'approvals' in path:
                return original_makedirs(approval_dir, exist_ok=exist_ok)
            return original_makedirs(path, exist_ok=exist_ok)
        
        # Temporarily replace makedirs
        os.makedirs = mock_makedirs
        
        try:
            success = self.rd_manager.request_user_approval('test_plan.md', 'Test approval')
            assert success is True
            
            # Check that approval file was created
            files = os.listdir(approval_dir)
            assert len(files) == 1
            assert files[0].endswith('_approval_request.json')
            
            # Check content
            approval_file = os.path.join(approval_dir, files[0])
            with open(approval_file, 'r') as f:
                approval_data = json.load(f)
            
            assert approval_data['status'] == 'Pending'
            assert 'approval' in approval_data['message'].lower()
            
        finally:
            # Restore original makedirs
            os.makedirs = original_makedirs
            if original_approval_dir:
                self.rd_manager.approval_dir = original_approval_dir


class TestCodeQualityStandards:
    """Test compliance with code quality standards."""
    
    def test_type_hints_present(self):
        """Test that type hints are present in tool files."""
        tool_files = [
            'backend/tools/tool_template.py',
            'backend/tools/data_processor.py',
            'backend/tools/test_tool.py'
        ]
        
        for tool_file in tool_files:
            with open(tool_file, 'r') as f:
                content = f.read()
            
            # Check for type hint imports
            assert 'from typing import' in content or 'Dict[' in content or 'Any' in content
            
            # Check for function annotations
            assert 'def ' in content
            assert '->' in content  # Return type annotations
    
    def test_docstrings_present(self):
        """Test that docstrings are present."""
        tool_files = [
            'backend/tools/tool_template.py',
            'backend/tools/data_processor.py',
            'backend/tools/test_tool.py'
        ]
        
        for tool_file in tool_files:
            with open(tool_file, 'r') as f:
                content = f.read()
            
            # Check for docstrings
            assert '"""' in content
            assert 'Args:' in content or 'Returns:' in content
    
    def test_error_handling_present(self):
        """Test that error handling is present."""
        tool_files = [
            'backend/tools/tool_template.py',
            'backend/tools/data_processor.py',
            'backend/tools/test_tool.py'
        ]
        
        for tool_file in tool_files:
            with open(tool_file, 'r') as f:
                content = f.read()
            
            # Check for try/except blocks
            assert 'try:' in content
            assert 'except Exception' in content
    
    def test_logging_present(self):
        """Test that logging is present."""
        tool_files = [
            'backend/tools/tool_template.py',
            'backend/tools/data_processor.py',
            'backend/tools/test_tool.py'
        ]
        
        for tool_file in tool_files:
            with open(tool_file, 'r') as f:
                content = f.read()
            
            # Check for logging imports and usage
            assert 'import logging' in content
            assert 'logger.' in content


if __name__ == '__main__':
    # Run tests
    pytest.main([__file__, '-v'])