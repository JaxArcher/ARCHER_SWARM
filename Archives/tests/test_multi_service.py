"""
Test Multi-Service Integration for ARCHER SWARM 2.0

Tests the multi-service routing, response comparison, and service connectors.
"""

import asyncio
import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from src.services.multi_service import (
    MultiServiceManager, 
    ServiceType, 
    ServiceConfig, 
    QueryResult,
    MultiServiceResult,
    ContextRouter,
    ServiceConnector
)
from src.services.response_comparison import compare_responses, ComparisonResult


class TestMultiServiceManager:
    """Test MultiServiceManager class."""
    
    def test_initialization(self):
        """Test MultiServiceManager initialization."""
        manager = MultiServiceManager(min_parallel_services=2)
        
        assert manager.min_parallel_services == 2
        assert manager.enable_comparison == True
        assert manager.enable_code_detection == True
        assert len(manager._services) == 0
        assert len(manager._configs) == 0
    
    def test_add_service(self):
        """Test adding services to manager."""
        manager = MultiServiceManager()
        
        # Create mock connector
        mock_connector = Mock(spec=ServiceConnector)
        config = ServiceConfig(name="test")
        
        manager.add_service(mock_connector, ServiceType.CLAUDE, config)
        
        assert len(manager._services) == 1
        assert ServiceType.CLAUDE in manager._services
        assert manager._services[ServiceType.CLAUDE] == mock_connector
    
    def test_get_healthy_services(self):
        """Test getting healthy services."""
        manager = MultiServiceManager()
        
        # Add healthy service
        mock_connector = Mock(spec=ServiceConnector)
        config = ServiceConfig(name="healthy", enabled=True, consecutive_failures=0)
        manager.add_service(mock_connector, ServiceType.CLAUDE, config)
        
        # Add unhealthy service
        mock_connector2 = Mock(spec=ServiceConnector)
        config2 = ServiceConfig(name="unhealthy", enabled=True, consecutive_failures=3)
        manager.add_service(mock_connector2, ServiceType.CHATGPT, config2)
        
        healthy = manager._get_healthy_services()
        assert len(healthy) == 1
        assert ServiceType.CLAUDE in healthy
        assert ServiceType.CHATGPT not in healthy
    
    def test_code_detection(self):
        """Test code detection in responses."""
        manager = MultiServiceManager()
        
        # Test code with markdown
        assert manager._is_code_response("Here's some code:\n```python\ndef hello():\n    pass\n```") == True
        
        # Test code with function definition
        assert manager._is_code_response("def calculate(x, y):\n    return x + y") == True
        
        # Test regular text
        assert manager._is_code_response("The capital of France is Paris.") == False
        
        # Test with indentation
        assert manager._is_code_response("    if x > 0:\n        return x\n    else:\n        return 0") == True


class TestResponseComparison:
    """Test response comparison functions."""
    
    def test_compare_responses_basic(self):
        """Test basic response comparison."""
        responses = [
            "The capital of France is Paris.",
            "Paris is the capital of France.",
            "The capital of France is London."
        ]
        
        result = compare_responses(responses)
        
        assert 'similarity_score' in result
        assert 'contradictions' in result
        assert 'consistency_score' in result
        assert 'quality_scores' in result
        assert 'best_response_index' in result
        assert result['has_contradictions'] == True
    
    def test_compare_responses_identical(self):
        """Test comparison of identical responses."""
        responses = [
            "The capital of France is Paris.",
            "The capital of France is Paris.",
            "The capital of France is Paris."
        ]
        
        result = compare_responses(responses)
        
        assert result['similarity_score'] == 1.0
        assert result['consistency_score'] == 1.0
        assert result['has_contradictions'] == False
    
    def test_compare_responses_different(self):
        """Test comparison of completely different responses."""
        responses = [
            "The capital of France is Paris.",
            "The sky is blue.",
            "Apples are fruits."
        ]
        
        result = compare_responses(responses)
        
        assert result['similarity_score'] < 0.5
        assert result['has_contradictions'] == False


class TestContextRouter:
    """Test ContextRouter class."""
    
    def test_initialization(self):
        """Test ContextRouter initialization."""
        manager = MultiServiceManager()
        router = ContextRouter(manager)
        
        assert router.manager == manager
        assert len(router._context_rules) == 5
    
    def test_context_detection(self):
        """Test context detection."""
        manager = MultiServiceManager()
        router = ContextRouter(manager)
        
        # Test code detection
        assert router._detect_context("Write a Python function") == "code"
        
        # Test math detection
        assert router._detect_context("Calculate 2 + 2 = ?") == "math"
        
        # Test creative detection
        assert router._detect_context("Write a story about") == "creative"
        
        # Test technical detection
        assert router._detect_context("Explain the TCP protocol") == "technical"
        
        # Test general detection
        assert router._detect_context("What is the weather today?") == "general"


class TestServiceConnector:
    """Test ServiceConnector base class."""
    
    def test_service_connector_initialization(self):
        """Test ServiceConnector initialization."""
        config = ServiceConfig(name="test")
        connector = ServiceConnector(config)
        
        assert connector.config == config
        assert connector.is_available() == True
        
        # Test get_info
        info = connector.get_info()
        assert info['name'] == 'test'
        assert info['enabled'] == True


class TestIntegration:
    """Test integration between components."""
    
    @pytest.mark.asyncio
    async def test_multi_service_integration(self):
        """Test integration between multi-service components."""
        # Create manager
        manager = MultiServiceManager(min_parallel_services=2)
        
        # Create mock connectors
        mock_claude = Mock()
        mock_claude.query = AsyncMock(return_value={
            'response': 'Claude response',
            'tokens': 100,
            'usage': {'input_tokens': 50, 'output_tokens': 50}
        })
        
        mock_chatgpt = Mock()
        mock_chatgpt.query = AsyncMock(return_value={
            'response': 'ChatGPT response',
            'tokens': 120,
            'usage': {'prompt_tokens': 60, 'completion_tokens': 60}
        })
        
        # Add services
        manager.add_service(mock_claude, ServiceType.CLAUDE)
        manager.add_service(mock_chatgpt, ServiceType.CHATGPT)
        
        # Test query_all
        result = await manager.query_all("Test query")
        
        assert isinstance(result, MultiServiceResult)
        assert result.query == "Test query"
        assert len(result.results) == 2
        assert result.first_responder is not None
        assert result.services_queried == 2
        assert result.services_succeeded == 2
    
    @pytest.mark.asyncio
    async def test_context_router_integration(self):
        """Test ContextRouter integration."""
        # Create manager
        manager = MultiServiceManager()
        
        # Create mock connectors
        mock_claude = Mock()
        mock_claude.query = AsyncMock(return_value={
            'response': 'Claude response',
            'tokens': 100
        })
        
        mock_chatgpt = Mock()
        mock_chatgpt.query = AsyncMock(return_value={
            'response': 'ChatGPT response',
            'tokens': 120
        })
        
        # Add services
        manager.add_service(mock_claude, ServiceType.CLAUDE)
        manager.add_service(mock_chatgpt, ServiceType.CHATGPT)
        
        # Create router
        router = ContextRouter(manager)
        
        # Test route_query
        result = await router.route_query("Write a Python function")
        
        assert isinstance(result, MultiServiceResult)
        assert result.query == "Write a Python function"
        assert len(result.results) == 2


class TestPerformance:
    """Test performance characteristics."""
    
    @pytest.mark.asyncio
    async def test_query_performance(self):
        """Test query performance."""
        manager = MultiServiceManager()
        
        # Create fast mock connector
        mock_connector = Mock()
        mock_connector.query = AsyncMock(return_value={
            'response': 'Fast response',
            'tokens': 50
        })
        
        manager.add_service(mock_connector, ServiceType.CLAUDE)
        
        # Measure performance
        start_time = datetime.now()
        result = await manager.query_all("Test")
        end_time = datetime.now()
        
        latency = (end_time - start_time).total_seconds()
        
        # Should be fast with mock
        assert latency < 1.0
        assert result.total_latency < 1.0


class TestErrorHandling:
    """Test error handling."""
    
    @pytest.mark.asyncio
    async def test_service_failure_handling(self):
        """Test handling of service failures."""
        manager = MultiServiceManager()
        
        # Create failing connector
        mock_connector = Mock()
        mock_connector.query = AsyncMock(side_effect=Exception("Service error"))
        
        manager.add_service(mock_connector, ServiceType.CLAUDE)
        
        # Test with failing service
        result = await manager.query_all("Test")
        
        assert len(result.results) == 0
        assert result.services_queried == 1
        assert result.services_succeeded == 0
    
    @pytest.mark.asyncio
    async def test_partial_failure_handling(self):
        """Test handling of partial service failures."""
        manager = MultiServiceManager()
        
        # Create one working and one failing connector
        mock_good = Mock()
        mock_good.query = AsyncMock(return_value={
            'response': 'Good response',
            'tokens': 100
        })
        
        mock_bad = Mock()
        mock_bad.query = AsyncMock(side_effect=Exception("Service error"))
        
        manager.add_service(mock_good, ServiceType.CLAUDE)
        manager.add_service(mock_bad, ServiceType.CHATGPT)
        
        # Test with partial failure
        result = await manager.query_all("Test")
        
        assert len(result.results) == 1
        assert result.services_queried == 2
        assert result.services_succeeded == 1


# ============================================================================
# MAIN TEST FUNCTION
# ============================================================================

def run_all_tests():
    """Run all tests and report results."""
    
    # Run tests
    test_classes = [
        TestMultiServiceManager,
        TestResponseComparison,
        TestContextRouter,
        TestServiceConnector,
        TestIntegration,
        TestPerformance,
        TestErrorHandling
    ]
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    
    for test_class in test_classes:
        test_instance = test_class()
        
        # Get all test methods
        test_methods = [method for method in dir(test_instance) if method.startswith('test_')]
        
        for method_name in test_methods:
            total_tests += 1
            method = getattr(test_instance, method_name)
            
            try:
                if asyncio.iscoroutinefunction(method):
                    asyncio.run(method())
                else:
                    method()
                
                passed_tests += 1
                print(f"✅ {test_class.__name__}.{method_name}")
                
            except Exception as e:
                failed_tests += 1
                print(f"❌ {test_class.__name__}.{method_name}: {e}")
    
    # Print summary
    print(f"\n=== Test Summary ===")
    print(f"Total: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    print(f"Success Rate: {(passed_tests / total_tests * 100):.1f}%")
    
    return failed_tests == 0


if __name__ == "__main__":
    # Run all tests
    success = run_all_tests()
    
    if success:
        print("\n🎉 All tests passed!")
    else:
        print("\n💥 Some tests failed!")
        exit(1)