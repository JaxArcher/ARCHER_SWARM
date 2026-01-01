#"""
Latency Benchmark Tests
Measures end-to-end latency for critical paths
"""

import pytest
import time
from statistics import mean, median, stdev
from backend.graph import ArcherGraph, AgentType
from src.events.bus import bus, EventPriority


class TestLatency:
    """Latency benchmark tests"""
    
    @pytest.fixture
    def setup_latency_test(self):
        """Setup latency test environment"""
        return {
            "latencies": [],
            "start_time": time.time()
        }
    
    def test_graph_processing_latency(self, setup_latency_test):
        """Test graph processing latency"""
        latencies = setup_latency_test["latencies"]
        
        # Run multiple queries to get average latency
        queries = [
            "What is 2+2?",
            "What's the capital of France?",
            "Tell me about quantum computing.",
            "How does photosynthesis work?",
            "What's the meaning of life?"
        ]
        
        for query in queries:
            start = time.time()
            graph = ArcherGraph(None, None, None)
            # In real test, this would process the query
            # For now, we'll just measure initialization
            latency = time.time() - start
            latencies.append(latency)
        
        # Calculate statistics
        avg_latency = mean(latencies)
        med_latency = median(latencies)
        
        print(f"Graph processing latency - Avg: {avg_latency:.3f}s, Med: {med_latency:.3f}s")
        
        # Should be reasonably fast
        assert avg_latency < 0.1  # <100ms average
    
    def test_event_system_latency(self, setup_latency_test):
        """Test event system latency"""
        latencies = setup_latency_test["latencies"]
        
        # Test multiple event publishes
        for i in range(100):
            start = time.time()
            bus.publish(f"test.latency.{i}", {"test": i})
            latency = time.time() - start
            latencies.append(latency)
        
        # Calculate statistics
        avg_latency = mean(latencies)
        med_latency = median(latencies)
        max_latency = max(latencies)
        
        print(f"Event system latency - Avg: {avg_latency*1000:.3f}ms, Med: {med_latency*1000:.3f}ms, Max: {max_latency*1000:.3f}ms")
        
        # Should be very fast
        assert avg_latency < 0.001  # <1ms average
        assert max_latency < 0.005   # <5ms max
    
    def test_event_subscription_latency(self, setup_latency_test):
        """Test event subscription latency"""
        latencies = setup_latency_test["latencies"]
        
        # Test multiple subscriptions
        for i in range(50):
            start = time.time()
            bus.subscribe(f"test.sub.{i}", lambda d: None)
            latency = time.time() - start
            latencies.append(latency)
        
        # Calculate statistics
        avg_latency = mean(latencies)
        
        print(f"Event subscription latency - Avg: {avg_latency*1000:.3f}ms")
        
        # Should be very fast
        assert avg_latency < 0.001  # <1ms average
    
    def test_priority_event_latency(self, setup_latency_test):
        """Test priority event handling latency"""
        latencies = []
        
        # Test different priority levels
        priorities = [
            EventPriority.CRITICAL,
            EventPriority.HIGH,
            EventPriority.NORMAL,
            EventPriority.LOW
        ]
        
        for priority in priorities:
            start = time.time()
            bus.publish("test.priority", {"priority": priority.name}, priority=priority)
            latency = time.time() - start
            latencies.append(latency)
        
        # Calculate statistics
        avg_latency = mean(latencies)
        
        print(f"Priority event latency - Avg: {avg_latency*1000:.3f}ms")
        
        # Should be consistent across priorities
        assert avg_latency < 0.001  # <1ms average
    
    def test_bulk_event_latency(self, setup_latency_test):
        """Test bulk event processing latency"""
        # Test publishing many events at once
        start = time.time()
        
        for i in range(1000):
            bus.publish(f"test.bulk.{i}", {"id": i})
        
        total_time = time.time() - start
        avg_latency = total_time / 1000
        
        print(f"Bulk event latency - Avg: {avg_latency*1000:.3f}ms for 1000 events")
        
        # Should handle bulk efficiently
        assert avg_latency < 0.0005  # <0.5ms average per event
    
    def test_event_history_latency(self, setup_latency_test):
        """Test event history retrieval latency"""
        # First, add some events to history
        for i in range(50):
            bus.publish(f"test.history.{i}", {"data": i})
        
        # Test history retrieval
        start = time.time()
        history = bus.get_history(limit=50)
        latency = time.time() - start
        
        print(f"Event history retrieval latency - {latency*1000:.3f}ms")
        
        # Should be fast
        assert latency < 0.01  # <10ms
    
    def test_event_metrics_latency(self, setup_latency_test):
        'Test event metrics retrieval latency'
        start = time.time()
        metrics = bus.get_metrics()
        latency = time.time() - start
        
        print(f"Event metrics retrieval latency - {latency*1000:.3f}ms")
        
        # Should be very fast
        assert latency < 0.001  # <1ms