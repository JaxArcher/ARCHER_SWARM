# tests/test_web_it.py

import pytest
import asyncio
from src.voice.web_it_command import WebItCommand, setup_webit_command


class MockTTS:
    def __init__(self):
        self.spoken_texts = []
    
    def speak(self, text, **kwargs):
        self.spoken_texts.append(text)
        return True


@pytest.fixture
def mock_tts():
    return MockTTS()


@pytest.fixture
def webit(mock_tts):
    # Monkey patch the TTS manager
    webit = WebItCommand()
    webit.tts_manager = mock_tts
    return webit


@pytest.mark.asyncio
async def test_activation(webit, mock_tts):
    """Test web-it activation"""
    
    await webit.activate()
    
    assert webit.is_active()
    assert len(mock_tts.spoken_texts) > 0
    assert "activated" in mock_tts.spoken_texts[0].lower()


@pytest.mark.asyncio
async def test_deactivation(webit, mock_tts):
    """Test web-it deactivation"""
    
    await webit.activate()
    await webit.deactivate()
    
    assert not webit.is_active()
    assert "deactivated" in mock_tts.spoken_texts[-1].lower()


@pytest.mark.asyncio
async def test_idle_announcement(webit, mock_tts):
    """Test idle timeout announcement"""
    
    # Create webit with short idle threshold for testing
    webit = WebItCommand(idle_threshold=5)
    webit.tts_manager = mock_tts
    
    await webit.activate()
    initial_count = len(mock_tts.spoken_texts)
    
    # Wait for idle threshold (5s in test)
    await asyncio.sleep(6)
    
    # Should have announced
    assert len(mock_tts.spoken_texts) > initial_count


@pytest.mark.asyncio
async def test_query_tracking(webit):
    """Test query activity tracking"""
    
    await webit.activate()
    
    initial_queries = webit._total_queries_in_webit_mode
    
    await webit._on_query_processed({})
    
    assert webit._total_queries_in_webit_mode == initial_queries + 1


@pytest.mark.asyncio
async def test_statistics(webit):
    """Test statistics tracking"""
    
    await webit.activate()
    await webit._on_query_processed({})
    await webit.deactivate()
    
    stats = webit.get_stats()
    
    assert stats["total_activations"] == 1
    assert stats["total_queries"] == 1
    assert stats["total_active_time"] > 0


@pytest.mark.asyncio
async def test_command_handlers():
    """Test voice command handlers"""
    
    mock_tts = MockTTS()
    webit = WebItCommand()
    webit.tts_manager = mock_tts
    
    # Test activation command
    await webit._handle_webit_command({})
    assert webit.is_active()
    
    # Test deactivation command
    await webit._handle_webit_off({})
    assert not webit.is_active()
    
    # Test already active
    await webit._handle_webit_command({})
    assert "already active" in mock_tts.spoken_texts[-1].lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])