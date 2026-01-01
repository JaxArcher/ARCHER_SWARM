#!/usr/bin/env python3
"""
Test Ollama Connector

Comprehensive tests for the Ollama connector implementation.
"""

import pytest
import asyncio
from src.llm.connectors.ollama_connector import (
    OllamaConnector,
    OllamaModelConfig,
    create_ollama_connector
)


@pytest.fixture
async def connector():
    """Create test connector"""
    conn = await create_ollama_connector()
    yield conn
    await conn.close()


@pytest.mark.asyncio
async def test_connector_initialization():
    """Test connector initializes correctly"""
    connector = OllamaConnector()
    assert connector.base_url == "http://localhost:11434"
    assert connector.default_model == "llama3.1:8b"
    await connector.close()


@pytest.mark.asyncio
async def test_list_models(connector):
    """Test listing available models"""
    models = await connector.list_models()
    assert isinstance(models, list)
    assert len(models) > 0


@pytest.mark.asyncio
async def test_generate(connector):
    """Test non-streaming generation"""
    result = await connector.generate(
        prompt="What is 2+2?",
        model="llama3.1:8b"
    )
    
    assert "response" in result
    assert "tokens" in result
    assert "latency" in result
    assert result["latency"] > 0


@pytest.mark.asyncio
async def test_generate_stream(connector):
    """Test streaming generation"""
    tokens = []
    
    async for token in connector.generate_stream(
        prompt="Count from 1 to 3",
        model="llama3.1:8b"
    ):
        tokens.append(token)
    
    assert len(tokens) > 0


@pytest.mark.asyncio
async def test_chat(connector):
    """Test chat completion"""
    messages = [
        {"role": "user", "content": "Hello!"}
    ]
    
    result = await connector.chat(messages, model="llama3.1:8b")
    
    assert "response" in result
    assert len(result["response"]) > 0


@pytest.mark.asyncio
async def test_caching(connector):
    """Test response caching"""
    # First call
    result1 = await connector.generate("Test query", use_cache=True)
    assert result1.get("cached") == False
    
    # Second call (should be cached)
    result2 = await connector.generate("Test query", use_cache=True)
    assert result2.get("cached") == True


@pytest.mark.asyncio
async def test_stats(connector):
    """Test performance statistics"""
    # Make a request
    await connector.generate("Test", model="llama3.1:8b")
    
    stats = connector.get_stats()
    assert stats["total_requests"] > 0
    assert stats["avg_latency"] > 0


@pytest.mark.asyncio
async def test_error_handling(connector):
    """Test error handling for invalid model"""
    with pytest.raises(ValueError):
        await connector.generate(
            prompt="Test",
            model="nonexistent_model"
        )


@pytest.mark.asyncio
async def test_model_config():
    """Test model configuration"""
    config = OllamaModelConfig(
        name="llama3.1:8b",
        temperature=0.5,
        top_p=0.8
    )
    
    options = config.to_ollama_options()
    assert options["temperature"] == 0.5
    assert options["top_p"] == 0.8


@pytest.mark.asyncio
async def test_cache_management(connector):
    """Test cache management"""
    # Fill cache
    for i in range(10):
        await connector.generate(f"Test query {i}")
    
    # Check cache size
    stats = connector.get_stats()
    assert stats["cache_size"] > 0
    
    # Clear cache
    connector.clear_cache()
    stats = connector.get_stats()
    assert stats["cache_size"] == 0


@pytest.mark.asyncio
async def test_retry_mechanism():
    """Test retry mechanism (hard to test without mocking, but verify structure)"""
    connector = OllamaConnector(max_retries=3)
    assert connector.max_retries == 3
    await connector.close()


@pytest.mark.asyncio
async def test_performance_targets(connector):
    """Test that performance targets are being tracked"""
    # Make a few requests
    for i in range(3):
        await connector.generate(f"Quick test {i}")
    
    stats = connector.get_stats()
    avg_latency = stats["avg_latency"]
    
    # Just verify we're tracking, not actual performance (requires running services)
    assert avg_latency >= 0
    assert stats["total_requests"] == 3
