# tests/test_conversation_flow.py

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from src.voice.conversation_flow import (
    ConversationFlowManager,
    ConversationState,
    create_conversation_flow
)


@pytest.fixture
def mock_llm_router():
    """Create a mock LLM router"""
    router = Mock()
    router.assistant_stream = AsyncMock()
    return router


@pytest.fixture
def mock_master_graph():
    """Create a mock master graph"""
    graph = Mock()
    graph.process = AsyncMock(return_value={"response": "test response"})
    return graph


@pytest.fixture
def mock_thinking_engine():
    """Create a mock thinking engine"""
    engine = Mock()
    engine.start_thinking = AsyncMock()
    engine.stop_thinking = AsyncMock()
    return engine


@pytest.fixture
def conversation_flow(mock_llm_router, mock_master_graph, mock_thinking_engine):
    """Create conversation flow with mocks"""
    return ConversationFlowManager(
        llm_router=mock_llm_router,
        master_graph=mock_master_graph,
        thinking_engine=mock_thinking_engine
    )


@pytest.mark.asyncio
async def test_process_query(conversation_flow, mock_master_graph, mock_thinking_engine):
    """Test basic query processing"""
    
    result = await conversation_flow.process_query("test query")
    
    # Check that graph was called
    mock_master_graph.process.assert_called_once()
    
    # Check that thinking engine was used
    mock_thinking_engine.start_thinking.assert_called_once()
    mock_thinking_engine.stop_thinking.assert_called_once()
    
    # Check result
    assert result["response"] == "test response"
    assert result["latency"] > 0
    assert result["state"] == ConversationState.IDLE.value


@pytest.mark.asyncio
async def test_process_query_streaming(conversation_flow, mock_llm_router, mock_thinking_engine):
    """Test streaming query processing"""
    
    # Mock token stream
    async def mock_stream():
        yield "Hello"
        yield " world"
        yield "!"
    
    mock_llm_router.assistant_stream = mock_stream
    
    result = await conversation_flow.process_query_streaming("test query")
    
    # Check that thinking engine was used
    mock_thinking_engine.start_thinking.assert_called_once()
    mock_thinking_engine.stop_thinking.assert_called_once()
    
    # Check result
    assert result["response"] == "Hello world!"
    assert result["token_count"] == 3
    assert result["first_token_latency"] > 0
    assert result["latency"] > 0


@pytest.mark.asyncio
async def test_state_management(conversation_flow):
    """Test conversation state management"""
    
    # Initial state
    assert conversation_flow.get_state() == ConversationState.IDLE
    
    # During processing
    with patch.object(conversation_flow, 'process_query', new_callable=AsyncMock) as mock_process:
        mock_process.side_effect = asyncio.sleep(0.1)
        
        # Start processing
        task = asyncio.create_task(conversation_flow.process_query("test"))
        await asyncio.sleep(0.05)  # Let it start
        
        # Should be in THINKING or SPEAKING state
        state = conversation_flow.get_state()
        assert state in [ConversationState.THINKING, ConversationState.SPEAKING]
        
        # Complete processing
        await task
        
        # Should be back to IDLE
        assert conversation_flow.get_state() == ConversationState.IDLE


@pytest.mark.asyncio
async def test_interruption(conversation_flow):
    """Test conversation interruption"""
    
    # Set state to SPEAKING
    conversation_flow._state = ConversationState.SPEAKING
    
    # Request interruption
    conversation_flow.request_interruption()
    
    # Check state changed
    assert conversation_flow.get_state() == ConversationState.INTERRUPTED
    assert conversation_flow.metrics.total_interruptions == 1


@pytest.mark.asyncio
async def test_metrics_tracking(conversation_flow):
    """Test conversation metrics tracking"""
    
    # Process a query
    await conversation_flow.process_query("test query")
    
    # Check metrics
    metrics = conversation_flow.get_metrics()
    assert metrics["total_conversations"] == 1
    assert metrics["avg_latency"] > 0
    assert metrics["avg_response_length"] > 0
    assert metrics["total_interruptions"] == 0


@pytest.mark.asyncio
async def test_error_handling(conversation_flow, mock_master_graph):
    """Test error handling in query processing"""
    
    # Make graph processing fail
    mock_master_graph.process.side_effect = Exception("Test error")
    
    # Should raise exception
    with pytest.raises(Exception):
        await conversation_flow.process_query("test query")
    
    # State should be reset to IDLE
    assert conversation_flow.get_state() == ConversationState.IDLE


@pytest.mark.asyncio
async def test_create_conversation_flow():
    """Test conversation flow creation function"""
    
    mock_router = Mock()
    mock_graph = Mock()
    mock_thinking = Mock()
    
    flow = await create_conversation_flow(mock_router, mock_graph, mock_thinking)
    
    assert isinstance(flow, ConversationFlowManager)
    assert flow.llm_router == mock_router
    assert flow.graph == mock_graph
    assert flow.thinking == mock_thinking


if __name__ == "__main__":
    pytest.main([__file__, "-v"])