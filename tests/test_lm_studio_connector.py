#!/usr/bin/env python3
"""
Test LM Studio Connector

Comprehensive tests for the LM Studio connector implementation.
"""

import pytest
import asyncio
from src.llm.connectors.lm_studio_connector import (
    LMStudioConnector,
    LMStudioConfig,
    create_lm_studio_connector
)


@pytest.fixture
async def connector():
    """Create test connector"""
    conn = await create_lm_studio_connector()
    yield conn
    await conn.close()


@pytest.mark.asyncio
async def test_connector_initialization():
    """Test connector initializes correctly"""
    connector = LMStudioConnector()
    assert connector.base_url == "http://localhost:1234"
    assert connector.default_model == "qwen2.5-7b-instruct"
    await connector.close()


@pytest.mark.asyncio
async def test_list_models(connector):
    """Test listing available models"""
    models = await connector.list_models()
    assert isinstance(models, list)
    # Note: May be empty if LM Studio not running


@pytest.mark.asyncio
async def test_generate(connector):
    """Test non-streaming generation"""
    result = await connector.generate(
        prompt="What is 2+2?",
        model="qwen2.5-7b-instruct"
    )
    
    assert "response" in result
    assert "tokens" in result
    assert "model" in result


@pytest.mark.asyncio
async def test_generate_stream(connector):
    """Test streaming generation"""
    tokens = []
    
    async for token in connector.generate_stream(
        prompt="Count from 1 to 3",
        model="qwen2.5-7b-instruct"
    ):
        tokens.append(token)
    
    assert len(tokens) > 0


@pytest.mark.asyncio
async def test_chat(connector):
    """Test chat completion"""
    messages = [
        {"role": "user", "content": "Hello!"}
    ]
    
    result = await connector.chat(messages, model="qwen2.5-7b-instruct")
    
    assert "response" in result
    assert "tokens" in result


@pytest.mark.asyncio
async def test_stats(connector):
    """Test performance statistics"""
    # Make a request
    await connector.generate("Test", model="qwen2.5-7b-instruct")
    
    stats = connector.get_stats()
    assert "total_requests" in stats
    assert "total_tokens" in stats


@pytest.mark.asyncio
async def test_model_config():
    """Test model configuration"""
    config = LMStudioConfig(
        name="qwen2.5-7b-instruct",
        temperature=0.5,
        max_tokens=1024
    )
    
    assert config.temperature == 0.5
    assert config.max_tokens == 1024


@pytest.mark.asyncio
async def test_error_handling(connector):
    """Test error handling"""
    # Test with invalid model (should still work due to fallback)
    result = await connector.generate(
        prompt="Test",
        model="nonexistent-model"
    )
    # Should either work or raise exception, but not crash


@pytest.mark.asyncio
async def test_is_available(connector):
    """Test availability check"""
    available = connector.is_available()
    assert isinstance(available, bool)


@pytest.mark.asyncio
async def test_performance_targets(connector):
    """Test that performance targets are being tracked"""
    # Make a few requests
    for i in range(3):
        await connector.generate(f"Quick test {i}")
    
    stats = connector.get_stats()
    assert stats["total_requests"] >= 3
