# tests/test_thinking_aloud.py

import pytest
import asyncio
from src.voice.thinking_aloud import (
    ThinkingAloudEngine,
    ComplexityLevel,
    MutterConfig,
    setup_thinking_aloud
)


class MockTTS:
    """Mock TTS service for testing"""
    def __init__(self):
        self.spoken_texts = []
    
    def speak(self, text, **kwargs):
        self.spoken_texts.append(text)
        return True


@pytest.fixture
def mock_tts():
    return MockTTS()


@pytest.fixture
def engine(mock_tts):
    # Monkey patch the TTS manager
    engine = ThinkingAloudEngine()
    engine.tts_manager = mock_tts
    return engine


@pytest.mark.asyncio
async def test_complexity_assessment(engine):
    """Test query complexity assessment"""
    
    simple = engine._assess_complexity("hi")
    assert simple == ComplexityLevel.SIMPLE
    
    moderate = engine._assess_complexity("what is the weather today")
    assert moderate == ComplexityLevel.MODERATE
    
    complex = engine._assess_complexity("explain quantum entanglement in detail with examples")
    assert complex == ComplexityLevel.COMPLEX


@pytest.mark.asyncio
async def test_filler_sounds(engine, mock_tts):
    """Test filler sound selection"""
    
    filler = engine._get_filler()
    assert filler in engine.FILLER_SOUNDS
    
    # Test filler is spoken
    await engine.start_thinking(user_input="test query")
    assert len(mock_tts.spoken_texts) > 0
    assert mock_tts.spoken_texts[0] in engine.FILLER_SOUNDS


@pytest.mark.asyncio
async def test_mutter_generation(engine):
    """Test mutter verbalization"""
    
    mutter = engine._verbalize_step("searching", target="memories")
    assert mutter is not None
    assert "memories" in mutter.lower()
    
    mutter = engine._verbalize_step("found", count=3, items="documents")
    assert mutter is not None
    assert "3" in mutter or "three" in mutter.lower()


@pytest.mark.asyncio
async def test_context_manager(engine, mock_tts):
    """Test context manager usage"""
    
    async with engine.thinking_context(user_input="test"):
        assert engine._currently_thinking
        await asyncio.sleep(0.1)
    
    assert not engine._currently_thinking
    assert len(mock_tts.spoken_texts) > 0


@pytest.mark.asyncio
async def test_event_handlers(engine, mock_tts):
    """Test graph event handlers"""
    
    await engine.start_thinking(user_input="test")
    
    await engine.on_context_retrieved({"memory_count": 5})
    await asyncio.sleep(0.6)  # Wait for rate limit
    
    await engine.on_agent_selected({"agent": "ASSISTANT"})
    await asyncio.sleep(0.6)
    
    await engine.stop_thinking()
    
    # Should have spoken filler + mutters
    assert len(mock_tts.spoken_texts) >= 2


@pytest.mark.asyncio
async def test_statistics(engine):
    """Test statistics tracking"""
    
    await engine.start_thinking(user_input="test")
    await engine.mutter_step("analyzing")
    await engine.stop_thinking()
    
    stats = engine.get_stats()
    assert stats["total_sessions"] == 1
    assert stats["total_mutters"] >= 1


@pytest.mark.asyncio
async def test_setup_function():
    """Test setup function"""
    
    # Mock the bus subscribe
    from src.events.bus import bus
    original_subscribe = bus.subscribe_async
    
    subscribed_events = []
    
    def mock_subscribe(event_type, callback):
        subscribed_events.append(event_type)
        return original_subscribe(event_type, callback)
    
    bus.subscribe_async = mock_subscribe
    
    try:
        engine = setup_thinking_aloud()
        
        # Check that events were subscribed
        expected_events = [
            "graph.context_retrieved",
            "graph.agent_selected", 
            "graph.agent_executed",
            "graph.response_verified"
        ]
        
        for event in expected_events:
            assert event in subscribed_events
        
    finally:
        bus.subscribe_async = original_subscribe


if __name__ == "__main__":
    pytest.main([__file__, "-v"])