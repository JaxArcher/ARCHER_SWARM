#"""
Full Conversation Flow Integration Test
Tests complete voice-to-voice conversation pipeline

Pipeline: STT -> Graph -> LLM -> TTS -> GUI
"""

import pytest
import asyncio
import time
from typing import Dict, Any, List

from backend.graph import ArcherGraph, AgentType, ConversationState
from backend.master_graph import MasterGraph, create_master_graph
from src.events.bus import bus, EventPriority


class TestFullConversation:
    """Test complete conversation flow.
    
    Tests the entire pipeline from user input to response:
    1. Graph classification
    2. Memory retrieval
    3. Agent selection
    4. LLM processing
    5. Response verification
    6. Event publishing
    """
    
    @pytest.fixture
    async def setup_system(self):
        """Setup complete ARCHER system"""
        # Initialize components
        # Note: In real implementation, these would be actual instances
        # For testing, we'll use mock objects
        
        # Create a mock graph instance
        graph = ArcherGraph(None, None, None)  # Mock dependencies
        
        return {
            "graph": graph,
            "events_received": []
        }
    
    @pytest.mark.asyncio
    async def test_simple_query(self, setup_system):
        """Test simple factual query"""
        graph = setup_system["graph"]
        events_received = setup_system["events_received"]
        
        # Track events
        async def track_event(event_name, data):
            events_received.append(event_name)
        
        # Subscribe to all graph events
        bus.subscribe_async("graph.input_classified", lambda d: track_event("classified", d))
        bus.subscribe_async("graph.context_retrieved", lambda d: track_event("context", d))
        bus.subscribe_async("graph.agent_selected", lambda d: track_event("agent", d))
        bus.subscribe_async("graph.response_finalized", lambda d: track_event("finalized", d))
        
        # Process query
        start = time.time()
        result = await graph.process_query(
            user_input="What is 2+2?",
            user_id="test_user"
        )
        latency = time.time() - start
        
        # Assertions
        assert result is not None
        assert "response" in result
        assert len(result["response"]) > 0
        assert latency < 2.0  # Should complete in <2s
        
        # Verify event flow
        assert "classified" in events_received
        assert "agent" in events_received
        assert "finalized" in events_received
    
    @pytest.mark.asyncio
    async def test_complex_query(self, setup_system):
        """Test complex multi-step query"""
        graph = setup_system["graph"]
        
        result = await graph.process_query(
            user_input="Explain how quantum computing works and its applications in finance.",
            user_id="test_user"
        )
        
        # Assertions
        assert result is not None
        assert "response" in result
        assert len(result["response"]) > 50  # Complex answer should be longer
        assert result["intent"] == "explanation"  # Should classify as explanation
    
    @pytest.mark.asyncio
    async def test_agent_selection(self, setup_system):
        """Test agent selection for different query types"""
        graph = setup_system["graph"]
        
        # Test different query types
        test_cases = [
            ("I feel anxious about my presentation", AgentType.THERAPIST),
            ("What's a good workout routine?", AgentType.TRAINER),
            ("How should I invest $10,000?", AgentType.FINANCE),
            ("Tell me about the latest AI research", AgentType.RND),
        ]
        
        for query, expected_agent in test_cases:
            result = await graph.process_query(query, "test_user")
            
            # Verify agent selection
            assert result["agent"] == expected_agent.value
    
    @pytest.mark.asyncio
    async def test_verification_flow(self, setup_system):
        """Test verification for critical actions"""
        graph = setup_system["graph"]
        
        # Test query that should require verification
        result = await graph.process_query(
            user_input="Transfer $1000 to my savings account.",
            user_id="test_user"
        )
        
        # Should require verification for financial action
        assert result["verification_required"] is True
        assert result["verification_passed"] is not None
    
    @pytest.mark.asyncio
    async def test_error_handling(self, setup_system):
        """Test error handling in conversation flow"""
        graph = setup_system["graph"]
        
        # Test with empty input
        result = await graph.process_query("", "test_user")
        
        # Should handle gracefully
        assert "error" in result
        assert result["conversation_state"] == ConversationState.ERROR.value
    
    @pytest.mark.asyncio
    async def test_conversation_state(self, setup_system):
        """Test conversation state transitions"""
        graph = setup_system["graph"]
        
        # Test normal conversation flow
        result = await graph.process_query("Hello!", "test_user")
        
        # Should complete successfully
        assert result["conversation_state"] == ConversationState.COMPLETED.value
    
    @pytest.mark.asyncio
    async def test_performance_metrics(self, setup_system):
        """Test performance metrics tracking"""
        graph = setup_system["graph"]
        
        # Run multiple queries to test performance
        queries = [
            "What time is it?",
            "What's the weather today?",
            "Tell me a joke."
        ]
        
        total_time = 0
        for query in queries:
            start = time.time()
            result = await graph.process_query(query, "test_user")
            total_time += time.time() - start
            
            # Each query should complete quickly
            assert result["processing_time"] < 1.0
        
        # Average should be under target
        average_time = total_time / len(queries)
        assert average_time < 0.8  # Target: <1s average


class TestMultiServiceFlow:
    """Test multi-service coordination and comparison"""
    
    @pytest.mark.asyncio
    async def test_parallel_service_querying(self):
        """Test parallel service querying"""
        # This would test DEV04 multi-service functionality
        # For now, we'll test the basic structure
        
        # In real implementation, this would test:
        # - Parallel LLM queries
        # - Response comparison
        # - Contradiction detection
        # - First-responder selection
        
        pass  # Placeholder for DEV04 testing


class TestGUIIntegration:
    """Test GUI event integration"""
    
    @pytest.mark.asyncio
    async def test_event_to_gui_latency(self):
        """Test event-to-GUI latency"""
        # This would test DEV05 GUI integration
        # For now, we'll test the basic event system
        
        # Track event timing
        start_time = time.time()
        
        # Publish test event
        bus.publish("test.event", {"test": "data"}, priority=EventPriority.HIGH)
        
        latency = time.time() - start_time
        
        # Should be very fast
        assert latency < 0.01  # <10ms for event publishing
    
    @pytest.mark.asyncio
    async def test_gui_update_frequency(self):
        """Test GUI update frequency"""
        # This would test the refresh rate
        # For now, we'll just verify the event system works
        
        events_received = []
        
        def track_event(data):
            events_received.append(data)
        
        # Subscribe to test events
        bus.subscribe("test.gui_events", track_event)
        
        # Publish multiple events
        for i in range(10):
            bus.publish("test.gui_events", {"count": i})
        
        # Should receive all events
        assert len(events_received) == 10


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "--tb=short"])