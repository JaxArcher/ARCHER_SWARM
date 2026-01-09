# Simple Latency Test
import pytest
import time
from backend.graph import ArcherGraph
from src.events.bus import bus

class TestSimpleLatency:
    def test_basic_latency(self):
        """Test basic event system latency"""
        start = time.time()
        bus.publish("test.latency", {"test": "data"})
        latency = time.time() - start
        assert latency < 0.01  # <10ms
    
    def test_graph_initialization(self):
        """Test graph initialization time"""
        start = time.time()
        graph = ArcherGraph(None, None, None)
        latency = time.time() - start
        assert latency < 0.1  # <100ms