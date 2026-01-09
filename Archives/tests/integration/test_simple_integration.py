# Simple Integration Test
# Basic functionality tests for ARCHER components

import pytest
import time
from backend.graph import ArcherGraph, AgentType, ConversationState
from backend.master_graph import MasterGraph
from src.events.bus import bus, EventPriority


class TestSimpleIntegration:
    """Simple integration tests to validate basic functionality"""
    
    @pytest.fixture
    def setup_basic(self):
        """Setup basic test environment"""
        return {
            "events_received": [],
            "start_time": time.time()
        }
    
    def test_graph_initialization(self, setup_basic):
        """Test that graph can be initialized"""
        # This should not raise an exception
        graph = ArcherGraph(None, None, None)
        assert graph is not None
        
        # Test that it has the expected methods
        assert hasattr(graph, 'process_query')
        assert hasattr(graph, 'get_metrics')
    
    def test_master_graph_initialization(self, setup_basic):
        """Test that master graph can be initialized"""
        # This should not raise an exception
        master_graph = MasterGraph(None, None, None)
        assert master_graph is not None
        
        # Test that it has the expected methods
        assert hasattr(master_graph, 'process')
        assert hasattr(master_graph, 'get_metrics')
    
    def test_event_system(self, setup_basic):
        """Test that event system works"""
        events_received = setup_basic["events_received"]
        
        def track_event(data):
            events_received.append(data)
        
        # Subscribe to test event
        bus.subscribe("test.event", track_event)
        
        # Publish test event
        bus.publish("test.event", {"test": "data"})
        
        # Should receive the event
        assert len(events_received) == 1
        assert events_received[0]["test"] == "data"
    
    def test_event_priority(self, setup_basic):
        """Test event priority system"""
        # Test that event priority enum works
        assert EventPriority.CRITICAL.value == 0
        assert EventPriority.HIGH.value == 1
        assert EventPriority.NORMAL.value == 2
        assert EventPriority.LOW.value == 3
    
    def test_agent_types(self, setup_basic):
        """Test agent type enum"""
        # Test that agent types are defined
        assert AgentType.ASSISTANT.value == "assistant"
        assert AgentType.THERAPIST.value == "therapist"
        assert AgentType.TRAINER.value == "trainer"
        assert AgentType.FINANCE.value == "finance"
        assert AgentType.INVESTMENT.value == "investment"
        assert AgentType.RND.value == "rnd"
        assert AgentType.OBSERVER.value == "observer"
        assert AgentType.SUPERVISOR.value == "supervisor"
    
    def test_conversation_states(self, setup_basic):
        """Test conversation state enum"""
        # Test that conversation states are defined
        assert ConversationState.NEW.value == "new"
        assert ConversationState.ACTIVE.value == "active"
        assert ConversationState.VERIFICATION_REQUIRED.value == "verification_required"
        assert ConversationState.COMPLETED.value == "completed"
        assert ConversationState.ERROR.value == "error"
    
    def test_event_latency(self, setup_basic):
        """Test event system latency"""
        start_time = setup_basic["start_time"]
        
        # Publish event and measure time
        event_start = time.time()
        bus.publish("test.latency", {"test": "data"})
        latency = time.time() - event_start
        
        # Should be very fast
        assert latency < 0.01  # <10ms
    
    def test_event_history(self, setup_basic):
        """Test event history tracking"""
        # Get event history
        history = bus.get_history(limit=10)
        
        # Should return a list
        assert isinstance(history, list)
        
        # History should not be None
        assert history is not None
    
    def test_event_metrics(self, setup_basic):
        """Test event bus metrics"""
        # Get metrics
        metrics = bus.get_metrics()
        
        # Should have expected fields
        assert "total_events" in metrics
        assert "subscriber_count" in metrics
        assert "async_subscriber_count" in metrics
        assert "async_queue_size" in metrics